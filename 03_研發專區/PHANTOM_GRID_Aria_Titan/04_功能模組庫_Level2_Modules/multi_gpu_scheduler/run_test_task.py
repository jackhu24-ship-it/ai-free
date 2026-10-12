"""
PHANToM Grid :: Multi-GPU Pipeline Scheduler (PG-MOD-03-MPS)
Step 4: 任務級黑盒驗收腳本 (run_test_task.py)
雙場景驗收：
  Scenario A: 10 步黃金基準全流水線走通 (Overlap >= 85%, ZDR 100% 清零)
  Scenario B: 極限混沌故障注入壓測 (動態剛性阻尼 1.35x 介入、50GB 顯存硬熔斷退避)
"""

import sys
import gc
import weakref
from runner import MultiGPUPipelineSchedulerRunner, VRAMCeilingExceededException
from gpu_pipeline_engine import DualStreamPipelineEngine


class MockDistributedTensor:
    """模擬跨卡中介分佈式張量池"""
    def __init__(self, size=2048):
        self.data = bytearray(size)
    def zero_(self):
        for i in range(len(self.data)):
            self.data[i] = 0


def run_scenario_a():
    """Scenario A: 黃金基準 10 步連續排程測試"""
    print("\n[SCENARIO A] 啟動 10 步黃金基準排程測試 (Nominal 8-GPU)...")
    runner = MultiGPUPipelineSchedulerRunner(world_size=8, rank=0)
    engine = DualStreamPipelineEngine(rank=0)

    for step in range(1, 11):
        # Phase 1: 顯存水位審查 (正常 42GB)
        runner.phase1_ingress_gateway(current_vram_gib=42.0, nccl_alive=True)

        # Phase 2: 靜態緩衝池保護
        pool_status = runner.phase2_staging_buffer_guard(dynamic_alloc_detected=False)
        assert pool_status == "STATIC_POOL_READY"

        # Phase 3: 雙流並行與通訊遮蔽 (10ms 計算, 8.8ms 通訊 -> 88% Overlap)
        res = engine.execute_dual_stream_step(compute_work_ms=10.0, comm_work_ms=8.8)
        assert res["overlap_ratio"] >= 0.85, f"Step {step} Overlap 低於門檻！"

        damp, fsm_state = runner.phase3_compute_and_consensus(
            residual_error=0.05, overlap_ratio=res["overlap_ratio"]
        )
        assert damp == 1.0 and fsm_state == "NOMINAL"

        # Phase 4: ZDR 物理銷毀與 SHA-256 存證
        buf = MockDistributedTensor()
        wr = weakref.ref(buf)
        zdr_ok, proof_hash = runner.phase4_governance_zdr(buf)
        del buf
        gc.collect()

        assert wr() is None, f"Step {step} ZDR 銷毀失敗，記憶體殘留！"
        assert len(proof_hash) == 64

        print(f"  --> Step {step:02d}/10 PASS | Overlap: {res['overlap_ratio']*100:.1f}% | ZDR: Clean | Hash: {proof_hash[:12]}...")

    print("🏆 [SCENARIO A COMPLETED] 10/10 步驟全綠通過，零記憶體洩漏！\n")


def run_scenario_b():
    """Scenario B: 極限混沌故障注入壓測 (阻尼介入與硬熔斷)"""
    print("[SCENARIO B] 啟動極限混沌故障注入壓測 (Chaos Fault Injection)...")
    runner = MultiGPUPipelineSchedulerRunner(world_size=8, rank=0)
    engine = DualStreamPipelineEngine(rank=0)

    # 1. 測試殘差飄移 (0.12) -> 必須自動升級為 1.35x 剛性集群阻尼
    print("  --> [Chaos 1] 注入殘差飄移 e=0.12...")
    res = engine.execute_dual_stream_step(compute_work_ms=10.0, comm_work_ms=8.8)
    damp, fsm_state = runner.phase3_compute_and_consensus(residual_error=0.12, overlap_ratio=res["overlap_ratio"])
    assert damp == 1.35 and fsm_state == "COLLECTIVE_DAMPING_APPLIED"
    print("      ✔ 成功攔截並觸發 1.35x 剛性集群阻尼衰減！")

    # 2. 測試超額顯存 (52.0GB) -> 必須觸發硬熔斷
    print("  --> [Chaos 2] 注入超標顯存 52.0 GiB (> 50.0 GiB)...")
    hard_tripped = False
    try:
        runner.phase1_ingress_gateway(current_vram_gib=52.0, nccl_alive=True)
    except VRAMCeilingExceededException as e:
        hard_tripped = True
        print(f"      ✔ 成功觸發集體硬熔斷: {e}")
    assert hard_tripped, "Chaos 2 失敗：50GB 熔斷未生效！"

    print("🏆 [SCENARIO B COMPLETED] 混沌故障防禦全數命中，系統安全無虞！\n")


if __name__ == "__main__":
    print("=" * 70)
    print("⚡ PHANToM Grid :: PG-MOD-03-MPS STEP 4 BLACK-BOX TASK VALIDATION")
    print("=" * 70)
    run_scenario_a()
    run_scenario_b()
    print("=" * 70)
    print("🎖️ [ STEP 4 TEST TASK 100% PASS - READY FOR HANDOFF SIGN-OFF ]")
    print("=" * 70)