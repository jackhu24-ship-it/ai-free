"""
PHANToM Grid :: Distributed Swarm Consensus (PG-MOD-07-SWARM)
Step 4: 任務級黑盒驗收腳本 (run_test_task.py)
雙場景黑盒檢驗：
  Scenario A: 10 輪黃金基準集群連續共識流動 (Nominal Consensus, 1.0x, ZDR 物理銷毀)
  Scenario B: 極限混沌故障注入壓測 (拜占庭阻斷、1.35x 剛性阻尼、50GB 集群熔斷)
"""

import sys
import gc
import math
import hashlib
from pathlib import Path

# 掛載模組抽屜
CURRENT_DIR = Path(__file__).resolve().parent
if str(CURRENT_DIR) not in sys.path:
    sys.path.insert(0, str(CURRENT_DIR))

from runner import (
    SwarmConsensusRunner,
    CollectiveVRAMGuardException,
    ByzantineForkException,
    SwarmNodeState
)


def run_scenario_a():
    """Scenario A: 黃金基準 10 輪連續集群共識流動驗證"""
    print("\n[SCENARIO A] 啟動 10 輪黃金基準連續集群共識流動驗證...")
    runner = SwarmConsensusRunner(world_size=4, vram_hard_ceiling_gb=50.0)
    latencies = {0: 1.2, 1: 1.4, 2: 1.3, 3: 1.5}

    for step_id in range(1, 11):
        base_latents = [1.0 + (step_id * 0.01)] * 64
        nodes = [
            SwarmNodeState(0, 42.0 + (step_id * 0.1), 0.04),
            SwarmNodeState(1, 42.5 + (step_id * 0.1), 0.05),
            SwarmNodeState(2, 42.2 + (step_id * 0.1), 0.04),
            SwarmNodeState(3, 43.0 + (step_id * 0.1), 0.05),
        ]

        out_latents, receipt = runner.process_swarm_step(latencies, nodes, base_latents)

        assert len(out_latents) == 64
        assert receipt["damping_scalar"] == 1.0, f"Step {step_id}: Damping mismatch"
        assert receipt["zdr_verified"] is True, f"Step {step_id}: ZDR unverified"
        assert receipt["dvp_receipt_id"].startswith("SOL-DVP-0x"), f"Step {step_id}: DvP receipt invalid"
        assert receipt["overlap_ratio"] >= 80.0, f"Step {step_id}: Overlap ratio below threshold"

        print(f"  --> Step {step_id:02d}/10 PASS | Overlap: {receipt['overlap_ratio']}% | Damping: 1.0x | DvP: {receipt['dvp_receipt_id'][:18]}...")

    print("🏆 [SCENARIO A COMPLETED] 10/10 輪黃金集群共識全數通過，零記憶體殘留！\n")


def run_scenario_b():
    """Scenario B: 極限混沌故障注入壓測 (拜占庭抗分叉、阻尼躍遷、集體顯存硬熔斷)"""
    print("[SCENARIO B] 啟動極限混沌故障注入壓測 (Chaos Fault Injection)...")
    runner = SwarmConsensusRunner(world_size=4, vram_hard_ceiling_gb=50.0)
    latencies = {0: 1.2, 1: 1.4, 2: 1.3, 3: 1.5}
    base_latents = [2.0] * 64

    # 1. Chaos 1: 注入拜占庭惡意節點分叉 (Rank 3 離群 e=0.22) -> 必須秒級拒絕並拋出異常
    print("  --> [Chaos 1] 注入拜占庭數值分叉 (Rank 3 惡意殘差 0.22)...")
    nodes_byzantine = [
        SwarmNodeState(0, 42.0, 0.04),
        SwarmNodeState(1, 42.5, 0.04),
        SwarmNodeState(2, 42.2, 0.04),
        SwarmNodeState(3, 42.0, 0.22),  # 離群差值 0.18 > 0.10
    ]
    fork_intercepted = False
    try:
        runner.process_swarm_step(latencies, nodes_byzantine, base_latents)
    except ByzantineForkException as e:
        fork_intercepted = True
        print(f"      ✔ Phase 3 共識仲裁器精準捕獲拜占庭分叉並阻斷: {e}")
    assert fork_intercepted, "Chaos 1 失敗: 拜占庭分叉未被攔截！"

    # 2. Chaos 2: 注入集體對極漂移 (Mean e = 0.11) -> 必須觸發 1.35x 剛性集群阻尼
    print("  --> [Chaos 2] 注入集體對極幾何漂移 (殘差 e=0.11)...")
    nodes_drift = [
        SwarmNodeState(0, 43.0, 0.11),
        SwarmNodeState(1, 43.5, 0.12),
        SwarmNodeState(2, 43.2, 0.10),
        SwarmNodeState(3, 44.0, 0.11),
    ]
    out_damped, r2 = runner.process_swarm_step(latencies, nodes_drift, base_latents)
    assert r2["damping_scalar"] == 1.35, f"Chaos 2 失敗: 未觸發 1.35x 阻尼，目前為 {r2['damping_scalar']}"
    assert abs(out_damped[0] - (base_latents[0] / 1.35)) < 1e-5
    print("      ✔ 成功廣播並切換至 1.35x 剛性幾何集群阻尼！")

    # 3. Chaos 3: 注入集體顯存突波 (Rank 1 顯存 52.8 GiB > 50.0 GiB) -> 必須觸發全域熔斷
    print("  --> [Chaos 3] 注入顯存激增突波 (Rank 1 VRAM: 52.8 GiB > 50.0 GiB)...")
    nodes_vram_trip = [
        SwarmNodeState(0, 42.0, 0.04),
        SwarmNodeState(1, 52.8, 0.04),  # 超標 50.0 GB 硬紅線
        SwarmNodeState(2, 42.2, 0.04),
        SwarmNodeState(3, 43.0, 0.04),
    ]
    vram_tripped = False
    try:
        runner.process_swarm_step(latencies, nodes_vram_trip, base_latents)
    except CollectiveVRAMGuardException as e:
        vram_tripped = True
        print(f"      ✔ Phase 2 集體顯存哨兵精準觸發全域硬熔斷: {e}")
    assert vram_tripped, "Chaos 3 失敗: 50GB 集體熔斷未生效！"

    print("🏆 [SCENARIO B COMPLETED] 混沌故障防禦全數命中，系統安全無虞！\n")


def main():
    print("=" * 70)
    print("👑 PHANToM GRID :: TASK-LEVEL BLACKBOX ACCEPTANCE (STEP 4)")
    print("=" * 70)

    run_scenario_a()
    run_scenario_b()

    print("=" * 70)
    print("🏆 [ ALL 4 TASKS PASSED - PRODUCTION READY ]")
    print("=" * 70)


if __name__ == "__main__":
    main()