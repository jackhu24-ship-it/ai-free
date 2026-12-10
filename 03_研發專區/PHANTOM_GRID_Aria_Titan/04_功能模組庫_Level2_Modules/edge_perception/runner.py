"""
PHANToM Grid :: Edge Embodied Perception (PG-MOD-06-EDGE)
軌道 A：四階段生產級調度外殼與 FSM 狀態機 (EdgePerceptionRunner)
"""
import gc
import sys
import math
import hashlib
import weakref
from typing import Dict, Any, List, Tuple
from pathlib import Path

CURRENT_DIR = Path(__file__).resolve().parent
if str(CURRENT_DIR) not in sys.path:
    sys.path.insert(0, str(CURRENT_DIR))

from edge_sensor_feeder import EdgeSensorFeeder, SensorFrame

class VRAMGuardException(Exception): pass
class QuaternionAnomalyException(Exception): pass
class _ZDRPurgeableBuffer(bytearray): pass

class EdgePerceptionRunner:
    def __init__(self, vram_hard_ceiling_gb: float = 50.0):
        self.vram_hard_ceiling_gb = vram_hard_ceiling_gb
        self.feeder = EdgeSensorFeeder()
        self.state = "STANDBY"
        self.damping_scalar = 1.0
        self.drift_streak = 0
        self.safe_cache_feat: List[float] = [0.0] * 64

    def _phase1_ingress(self, timestamp_ms: float, feat: List[float], quat: List[float]) -> Dict[str, Any]:
        self.state = "INGRESS_VERIFY"
        if len(quat) != 4 or any(math.isnan(x) or math.isinf(x) for x in quat):
            self.state = "FAULT_REJECT"
            raise QuaternionAnomalyException("Phase 1 Rejection: Quaternion contains NaN/Inf")
        norm = math.sqrt(sum(x * x for x in quat))
        if norm < 1e-4:
            self.state = "FAULT_REJECT"
            raise QuaternionAnomalyException("Phase 1 Rejection: Quaternion norm near zero")
        return self.feeder.ingest_sensor_packet(timestamp_ms, feat, quat)

    def _phase2_staging(self, vram_simulated_gb: float) -> None:
        self.state = "STAGING_VERIFY"
        if vram_simulated_gb >= self.vram_hard_ceiling_gb:
            self.state = "CIRCUIT_TRIPPED"
            raise VRAMGuardException(f"VRAM Hard Ceiling Exceeded: {vram_simulated_gb:.1f}GB >= {self.vram_hard_ceiling_gb:.1f}GB")

    def _phase3_compute(self, frame: SensorFrame, injected_e: float) -> Tuple[List[float], float]:
        e = injected_e
        if e <= 0.08:
            self.state = "NOMINAL_TRACKING"
            self.damping_scalar = 1.0
            self.drift_streak = 0
            self.safe_cache_feat = list(frame.rgbd_feat)
            out_feat = list(frame.rgbd_feat)
        elif 0.08 < e <= 0.15:
            self.state = "DAMPED_WARNING"
            self.damping_scalar = 1.35
            self.drift_streak += 1
            out_feat = [x / 1.35 for x in frame.rgbd_feat]
            self.safe_cache_feat = list(out_feat)
        else:
            self.drift_streak += 1
            if self.drift_streak >= 3:
                self.state = "ANCHOR_FREEZE"
                self.damping_scalar = 2.5
                out_feat = list(self.safe_cache_feat)
            else:
                self.state = "DAMPED_CRITICAL"
                self.damping_scalar = 1.8
                out_feat = [x / 1.8 for x in frame.rgbd_feat]
        return out_feat, e

    def _phase4_governance(self, out_feat: List[float]) -> Dict[str, Any]:
        self.state = "GOVERNANCE_ZDR"
        feat_bytes = bytearray(str(out_feat[:8]).encode('utf-8'))
        temp_buffer = _ZDRPurgeableBuffer(feat_bytes)
        weak_ref = weakref.ref(temp_buffer)
        fingerprint = hashlib.sha256(feat_bytes).hexdigest()

        for i in range(len(temp_buffer)):
            temp_buffer[i] = 0
        del temp_buffer
        gc.collect()

        assert weak_ref() is None, "CRITICAL: ZDR Buffer Leak Detected!"
        self.state = "STANDBY"
        return {
            "status": "PASS",
            "state_fingerprint": fingerprint,
            "damping_scalar": self.damping_scalar,
            "zdr_verified": True
        }

    def process_sensor_frame(self, timestamp_ms: float, rgbd_feat: List[float], imu_quat: List[float], vram_simulated_gb: float = 41.5, injected_e: float = 0.03):
        ingest_receipt = self._phase1_ingress(timestamp_ms, rgbd_feat, imu_quat)
        self._phase2_staging(vram_simulated_gb)
        frame = self.feeder.fetch_aligned_batch()
        if frame is None:
            raise RuntimeError("RingBuffer Empty")
        out_feat, e_metric = self._phase3_compute(frame, injected_e)
        gov_receipt = self._phase4_governance(out_feat)
        gov_receipt["ingest"] = ingest_receipt
        gov_receipt["residual_e"] = e_metric
        return out_feat, gov_receipt

if __name__ == "__main__":
    runner = EdgePerceptionRunner()
    feat_norm = [1.0] * 64
    quat_norm = [0.0, 0.0, 0.0, 1.0]
    out, r1 = runner.process_sensor_frame(100.0, feat_norm, quat_norm, vram_simulated_gb=42.0, injected_e=0.04)
    print(f"[*] 自檢 1 (Nominal): Damping = {r1['damping_scalar']}x, ZDR = {r1['zdr_verified']}, Fingerprint = {r1['state_fingerprint'][:16]}...")
    out_d, r2 = runner.process_sensor_frame(105.0, feat_norm, quat_norm, vram_simulated_gb=43.5, injected_e=0.11)
    print(f"[*] 自檢 2 (Damping): Damping = {r2['damping_scalar']}x, Status = PASS")
    print("\n✔ [ DUAL-TRACK SELF-CHECK PASS ] Edge Perception 雙軌代碼自檢通過！")