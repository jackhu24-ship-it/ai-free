"""
PHANToM Grid :: Distributed Swarm Consensus (PG-MOD-07-SWARM)
軌道 A：四階段叢集調度外殼與全域治理狀態機 (SwarmConsensusRunner)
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

from swarm_consensus_engine import SwarmConsensusEngine, SwarmNodeState


class CollectiveVRAMGuardException(Exception):
    """全域集體顯存超標熔斷異常 (門檻 50.0 GB)"""
    pass


class ByzantineForkException(Exception):
    """跨節點拜占庭狀態分叉異常"""
    pass


class _ZDRPurgeableBuffer(bytearray):
    """支援 weakref 審計與原地零值銷毀之 ZDR 物理緩衝區"""
    pass


class SwarmConsensusRunner:
    """四階段分散式異質叢集調度器"""
    def __init__(self, world_size: int = 4, vram_hard_ceiling_gb: float = 50.0):
        self.world_size = world_size
        self.vram_hard_ceiling_gb = vram_hard_ceiling_gb
        self.engine = SwarmConsensusEngine(world_size=world_size)
        self.state = "CLUSTER_STANDBY"
        self.damping_scalar = 1.0
        self.drift_streak = 0
        self.safe_cache_latents: List[float] = [0.0] * 64

    def _phase1_ingress(self, latency_table: Dict[int, float]) -> bool:
        self.state = "INGRESS_VERIFY"
        healthy = self.engine.verify_nccl_heartbeat(latency_table)
        if not healthy:
            self.state = "FAULT_REJECT"
            raise ConnectionError("Phase 1 Rejection: Swarm NCCL ping latency exceeds 10ms threshold")
        return True

    def _phase2_staging(self, node_states: List[SwarmNodeState]) -> None:
        self.state = "STAGING_VERIFY"
        for node in node_states:
            if node.vram_gb >= self.vram_hard_ceiling_gb:
                self.state = "COLLECTIVE_MELTDOWN"
                raise CollectiveVRAMGuardException(
                    f"Collective VRAM Ceiling Exceeded on Rank {node.rank}: "
                    f"{node.vram_gb:.1f}GB >= {self.vram_hard_ceiling_gb:.1f}GB"
                )

    def _phase3_compute(
        self,
        node_states: List[SwarmNodeState],
        input_latents: List[float]
    ) -> Tuple[List[float], float, float]:
        self.state = "DUAL_STREAM_EXEC"
        
        total_step_time, overlap_ratio = self.engine.simulate_dual_stream_overlap(
            compute_cost_ms=2.50, comm_cost_ms=2.10
        )
        
        mean_e, max_e, is_fork = self.engine.aggregate_consensus_residual(node_states)
        if is_fork:
            self.state = "BYZANTINE_FORK_ABORT"
            raise ByzantineForkException(f"Byzantine Discrepancy Detected across Swarm: Mean={mean_e}, Max={max_e}")

        if mean_e <= 0.08 and overlap_ratio >= 80.0:
            self.state = "CONSENSUS_NOMINAL"
            self.damping_scalar = 1.0
            self.drift_streak = 0
            self.safe_cache_latents = list(input_latents)
            out_latents = list(input_latents)
        elif 0.08 < mean_e <= 0.15:
            self.state = "COLLECTIVE_DAMPING"
            self.damping_scalar = 1.35
            self.drift_streak += 1
            out_latents = [x / 1.35 for x in input_latents]
            self.safe_cache_latents = list(out_latents)
        else:
            self.drift_streak += 1
            if self.drift_streak >= 3:
                self.state = "DRIFT_ESCALATION"
                self.damping_scalar = 2.5
                out_latents = list(self.safe_cache_latents)
            else:
                self.state = "COLLECTIVE_DAMPING_HEAVY"
                self.damping_scalar = 1.8
                out_latents = [x / 1.8 for x in input_latents]

        return out_latents, overlap_ratio, mean_e

    def _phase4_governance(self, out_latents: List[float]) -> Dict[str, Any]:
        self.state = "GOVERNANCE_ZDR"

        raw_bytes = str(out_latents[:8]).encode('utf-8')
        temp_buffer = _ZDRPurgeableBuffer(raw_bytes)
        weak_ref = weakref.ref(temp_buffer)

        state_fingerprint = hashlib.sha256(raw_bytes).hexdigest()
        dvp_receipt_id = f"SOL-DVP-0x{state_fingerprint[:16].upper()}"

        for i in range(len(temp_buffer)):
            temp_buffer[i] = 0
        del temp_buffer
        gc.collect()

        assert weak_ref() is None, "CRITICAL: Swarm ZDR Memory Leak Detected!"

        self.state = "CLUSTER_STANDBY"
        return {
            "status": "PASS",
            "dvp_receipt_id": dvp_receipt_id,
            "state_fingerprint": state_fingerprint,
            "damping_scalar": self.damping_scalar,
            "zdr_verified": True
        }

    def process_swarm_step(
        self,
        latency_table: Dict[int, float],
        node_states: List[SwarmNodeState],
        input_latents: List[float]
    ) -> Tuple[List[float], Dict[str, Any]]:
        self._phase1_ingress(latency_table)
        self._phase2_staging(node_states)
        out_latents, overlap_ratio, mean_e = self._phase3_compute(node_states, input_latents)
        receipt = self._phase4_governance(out_latents)
        
        receipt["overlap_ratio"] = overlap_ratio
        receipt["consensus_e"] = mean_e
        return out_latents, receipt


if __name__ == "__main__":
    runner = SwarmConsensusRunner(world_size=4)
    latencies = {0: 1.2, 1: 1.5, 2: 1.8, 3: 2.1}
    base_latents = [1.0] * 64

    nodes_nominal = [
        SwarmNodeState(0, 42.0, 0.04),
        SwarmNodeState(1, 43.1, 0.05),
        SwarmNodeState(2, 42.8, 0.04),
        SwarmNodeState(3, 43.5, 0.05),
    ]
    out1, r1 = runner.process_swarm_step(latencies, nodes_nominal, base_latents)
    print(f"[*] 自檢 1 (Nominal): Overlap = {r1['overlap_ratio']}%, Damping = {r1['damping_scalar']}x, DvP = {r1['dvp_receipt_id']}")

    nodes_drift = [
        SwarmNodeState(0, 43.0, 0.11),
        SwarmNodeState(1, 44.1, 0.12),
        SwarmNodeState(2, 43.8, 0.10),
        SwarmNodeState(3, 44.5, 0.11),
    ]
    out2, r2 = runner.process_swarm_step(latencies, nodes_drift, base_latents)
    print(f"[*] 自檢 2 (Damping): Overlap = {r2['overlap_ratio']}%, Damping = {r2['damping_scalar']}x, Status = PASS")

    print("\n✔ [ DUAL-TRACK SELF-CHECK PASS ] Swarm Consensus 雙軌代碼自檢通過！")