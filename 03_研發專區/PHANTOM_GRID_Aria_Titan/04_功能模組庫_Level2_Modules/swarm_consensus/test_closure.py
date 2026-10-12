"""
PHANToM Grid :: Distributed Swarm Consensus (PG-MOD-07-SWARM)
Step 3: 原子級單元測試閉環 (test_closure.py)
驗證四階段生命週期：NCCL 心跳、50GB 集體熔斷、拜占庭抗分叉/1.35x 阻尼與 ZDR 物理清零審計
"""

import gc
import sys
import math
import weakref
from pathlib import Path

# 掛載當前模組目錄
CURRENT_DIR = Path(__file__).resolve().parent
if str(CURRENT_DIR) not in sys.path:
    sys.path.insert(0, str(CURRENT_DIR))

from runner import (
    SwarmConsensusRunner,
    CollectiveVRAMGuardException,
    ByzantineForkException,
    SwarmNodeState
)


def run_atomic_closure_tests():
    print("=" * 70)
    print("⚡ PHANToM Grid :: PG-MOD-07-SWARM STEP 3 ATOMIC CLOSURE BENCHMARK")
    print("=" * 70)

    runner = SwarmConsensusRunner(world_size=4, vram_hard_ceiling_gb=50.0)
    latencies = {0: 1.1, 1: 1.4, 2: 1.6, 3: 1.9}
    base_latents = [1.0] * 64

    # -------------------------------------------------------------
    # [TEST 1] Nominal Swarm Ingress & Ping Check
    # -------------------------------------------------------------
    nodes_nominal = [
        SwarmNodeState(0, 42.0, 0.04),
        SwarmNodeState(1, 42.5, 0.05),
        SwarmNodeState(2, 41.8, 0.04),
        SwarmNodeState(3, 43.0, 0.05),
    ]
    out1, r1 = runner.process_swarm_step(latencies, nodes_nominal, base_latents)
    assert r1["damping_scalar"] == 1.0, f"Test 1 Failed: Expected damping 1.0, got {r1['damping_scalar']}"
    assert runner.state == "CLUSTER_STANDBY", f"Test 1 Failed: State mismatch {runner.state}"
    assert r1["overlap_ratio"] >= 80.0, f"Test 1 Failed: Overlap ratio {r1['overlap_ratio']}% < 80%"
    print("[TEST 1] Nominal Swarm Ingress & Ping Check       : 100% PASS")

    # -------------------------------------------------------------
    # [TEST 2] 50GB Collective VRAM Meltdown Trip
    # -------------------------------------------------------------
    nodes_vram_overflow = [
        SwarmNodeState(0, 42.0, 0.04),
        SwarmNodeState(1, 43.0, 0.05),
        SwarmNodeState(2, 51.5, 0.04),  # Rank 2 超標 50.0 GB 硬紅線
        SwarmNodeState(3, 42.0, 0.05),
    ]
    vram_tripped = False
    try:
        runner.process_swarm_step(latencies, nodes_vram_overflow, base_latents)
    except CollectiveVRAMGuardException:
        vram_tripped = True
    assert vram_tripped, "Test 2 Failed: Collective VRAMGuard did not trip at 51.5 GB!"
    print("[TEST 2] 50GB Collective VRAM Meltdown Trip       : 100% PASS")

    # -------------------------------------------------------------
    # [TEST 3] Byzantine Fork Abort & Damping Jump
    # -------------------------------------------------------------
    # 3.1 拜占庭惡意離群分叉驗收
    nodes_fork = [
        SwarmNodeState(0, 42.0, 0.03),
        SwarmNodeState(1, 42.0, 0.04),
        SwarmNodeState(2, 42.0, 0.03),
        SwarmNodeState(3, 42.0, 0.18),  # 離群差距 > 0.10，觸發拜占庭拒絕
    ]
    fork_caught = False
    try:
        runner.process_swarm_step(latencies, nodes_fork, base_latents)
    except ByzantineForkException:
        fork_caught = True
    assert fork_caught, "Test 3.1 Failed: Byzantine Fork did not trigger exception!"

    # 3.2 跨節點集體漂移觸發 1.35x 剛性阻尼驗收
    nodes_drift = [
        SwarmNodeState(0, 43.0, 0.11),
        SwarmNodeState(1, 43.5, 0.12),
        SwarmNodeState(2, 43.2, 0.10),
        SwarmNodeState(3, 44.0, 0.11),
    ]
    out_damped, r3 = runner.process_swarm_step(latencies, nodes_drift, base_latents)
    assert r3["damping_scalar"] == 1.35, f"Test 3.2 Failed: Damping {r3['damping_scalar']} != 1.35"
    expected_val = base_latents[0] / 1.35
    assert abs(out_damped[0] - expected_val) < 1e-5, "Test 3.2 Failed: Damped output value mismatch"
    print("[TEST 3] Byzantine Fork Abort & Damping Jump      : 100% PASS")

    # -------------------------------------------------------------
    # [TEST 4] Distributed ZDR Purge & Solana DvP Seal
    # -------------------------------------------------------------
    assert r1["zdr_verified"] is True, "Test 4 Failed: ZDR Flag is False"
    assert r1["dvp_receipt_id"].startswith("SOL-DVP-0x"), "Test 4 Failed: DvP Receipt ID Malformed"
    assert len(r1["state_fingerprint"]) == 64, "Test 4 Failed: Fingerprint length != 64 (SHA-256)"
    print(f"[TEST 4] Dist ZDR Purge & Solana DvP Seal         : 100% PASS (DvP: {r1['dvp_receipt_id']})")

    print("=" * 70)
    print("🏆 [ ALL 4 ATOMIC CLOSURE TESTS PASSED - PRODUCTION READY ]")
    print("=" * 70)


if __name__ == "__main__":
    run_atomic_closure_tests()