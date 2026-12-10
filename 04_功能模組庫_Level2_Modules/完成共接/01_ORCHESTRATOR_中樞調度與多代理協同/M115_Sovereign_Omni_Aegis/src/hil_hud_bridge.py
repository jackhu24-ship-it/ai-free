# -*- coding: utf-8 -*-
"""
PHANToM Grid - M115_SOVEREIGN_OMNI_AEGIS_V3_SS:
Arduino 0-5V 3-Ch TMR HIL Serial Driver + :9090 VRAM Hub + :9091 7-Inch HUD Voice Bridge
Pure ASCII Compliant per Section 3.4.24.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.request
from pathlib import Path
from typing import Dict, List, Optional, Tuple

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "src" / "kernels"))

from runner import SovereignOmniAegisRunner

TELEMETRY_9090_URL = "http://127.0.0.1:9090/telemetry/history"
NEXUS_9091_TRIGGER_URL = "http://127.0.0.1:9091/trigger"


class OmniAegisHilHudBridge:
    def __init__(
        self,
        com_port: str = "COM3",
        baudrate: int = 115200,
        force_min_n: float = -600.0,
        force_max_n: float = 600.0,
        module_root: Optional[Path] = None,
    ) -> None:
        self.com_port = com_port
        self.baudrate = baudrate
        self.force_min_n = force_min_n
        self.force_max_n = force_max_n
        self.runner = SovereignOmniAegisRunner(
            module_root=str(module_root or ROOT),
            hardware_mode="HIL_PHYSICAL",
        )
        self.seq_id = 0

    def adc_to_force_n(self, raw_adc: int, adc_bits: int = 10, v_ref: float = 5.0) -> Tuple[float, float, bool]:
        max_cnt = (1 << adc_bits) - 1
        voltage = (max(0, min(max_cnt, raw_adc)) / max_cnt) * v_ref
        if voltage < 0.25 or voltage > 4.75:
            return round(voltage, 3), 999.0, False
        clamped_v = max(0.5, min(4.5, voltage))
        ratio = (clamped_v - 0.5) / 4.0
        force_n = self.force_min_n + ratio * (self.force_max_n - self.force_min_n)
        return round(voltage, 3), round(force_n, 2), True

    def fetch_9090_vram_bytes(self) -> int:
        try:
            with urllib.request.urlopen(TELEMETRY_9090_URL, timeout=0.1) as resp:
                frames = json.loads(resp.read().decode("utf-8"))
                if isinstance(frames, list) and frames:
                    vram_mb = float(frames[-1].get("vram_used_mb", 16384.0))
                    return int(vram_mb * 1024 * 1024)
        except Exception:
            pass
        return 16 * (1024**3)

    def push_9091_hud_event(self, tel: Dict, voltages: List[float], health: List[bool]) -> bool:
        event_id = f"M115-HIL-{self.seq_id}-{int(time.time() * 1000)}"
        payload = {
            "task_id": event_id,
            "module_id": "M115_SOVEREIGN_OMNI_AEGIS_V3_SS",
            "source_brain": "OMNI_AEGIS_HIL_TMR",
            "metrics": {
                "event_id": event_id,
                "state": tel["state"],
                "sto_engaged": tel["sto_engaged"],
                "hitl_gate_locked": tel["hitl_gate_locked"],
                "tmr_seu_corrected": tel["tmr_seu_corrected"],
                "trip_reason": tel["trip_reason"],
                "voted_force_n": tel["voted_external_force"],
                "hil_voltages_v": voltages,
                "hil_channel_health": health,
                "damping_scalar": tel["damping_scalar"],
                "zdr_passes": tel["zdr_passes"],
                "zdr_residual_mb": tel["zdr_residual_mb"],
                "worm_receipt_id": tel["worm_receipt_id"],
            },
        }
        req = urllib.request.Request(
            NEXUS_9091_TRIGGER_URL,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=1.0) as resp:
                return 200 <= resp.status < 300
        except Exception:
            return False

    def process_serial_packet(self, pkt: Dict) -> Dict:
        self.seq_id += 1
        bits = int(pkt.get("bits", 10))
        v_ref = float(pkt.get("v_ref", 5.0))
        v1, f1, ok1 = self.adc_to_force_n(int(pkt["ch1"]), bits, v_ref)
        v2, f2, ok2 = self.adc_to_force_n(int(pkt["ch2"]), bits, v_ref)
        v3, f3, ok3 = self.adc_to_force_n(int(pkt["ch3"]), bits, v_ref)

        vram_bytes = self.fetch_9090_vram_bytes()
        tel = self.runner.step_omni_cycle(
            seq_id=self.seq_id,
            master_pos=0.45,
            master_vel=0.12,
            slave_pos=0.42,
            slave_vel=0.10,
            external_force=(f1, f2, f3),
            vram_used_bytes=(vram_bytes, vram_bytes, vram_bytes),
        )
        tel["hud_9091_acked"] = self.push_9091_hud_event(tel, [v1, v2, v3], [ok1, ok2, ok3])
        tel["hil_voltages_v"] = [v1, v2, v3]
        return tel

    def run_dry_hil_verification(self, fast_mode: bool = False) -> None:
        stream: List[Dict] = [
            {"ch1": 635, "ch2": 635, "ch3": 635, "bits": 10, "v_ref": 5.0},
            {"ch1": 635, "ch2": 635, "ch3": 10, "bits": 10, "v_ref": 5.0},
            {"ch1": 911, "ch2": 911, "ch3": 911, "bits": 10, "v_ref": 5.0},
        ]
        for pkt in stream:
            res = self.process_serial_packet(pkt)
            if res["sto_engaged"]:
                self.runner.execute_3pass_dod_zdr_purge()
                break
            if not fast_mode:
                time.sleep(0.5)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--fast", action="store_true")
    args = parser.parse_args()
    bridge = OmniAegisHilHudBridge()
    if args.dry_run:
        bridge.run_dry_hil_verification(fast_mode=args.fast)
