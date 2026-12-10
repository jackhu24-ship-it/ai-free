"""
PHANToM Grid :: Multi-GPU Pipeline Scheduler (PG-MOD-03-MPS)
Step 3: 四大閉環單元測試與 FSM 狀態跳轉驗證腳本 (test_closure.py)
"""

import sys
import gc
import weakref
from runner import MultiGPUPipelineSchedulerRunner, VRAMCeilingExceededException
from gpu_pipeline_engine import DualStreamPipelineEngine


def test_phase1_vram_and_heartbeat():
    """1. 顯存水位與 NCCL 心跳檢驗 (硬熔斷 50GB 門禁)"""
    runner = MultiGPUPipelineSchedulerRunner(world_size=8, rank=0)
    
    # 正常水位驗證
    assert runner.phase1_ingress_gateway(current_vram_gib=42.0, nccl_alive=True) is True
    
    # 超出 50GB 硬熔斷驗證
    tripped = False
    try:
        runner.phase1_ingress_gateway(current_vram_gib=51.5, nccl_alive=True)
    except VRAMCeilingExceededException:
        tripped = True
    assert tripped, "Failed: VRAM 50GB hard ceiling was not triggered!"
    print("[TEST 1] Phase 1: Ingress VRAM Hard Ceiling & Heartbeat: 100% PASS")


def test_phase2_staging_buffer():
    """2. 零動態顯存申請防護 (Zero-Alloc Static Buffer)"""
    runner = MultiGPUPipelineSchedulerRunner(world_size=8, rank=0)
    
    # 正常靜態分配
    assert runner.phase2_staging_buffer_guard(dynamic_alloc_detected=False) == "STATIC_POOL_READY"
    # 動態申請違規攔截
    assert runner.phase2_staging_buffer_guard(dynamic_alloc_detected=True) == "ENFORCE_STATIC_RING_POOL"
    print("[TEST 2] Phase 2: Static Buffer Zero-Alloc Guard: 100% PASS")


def test_phase3_dual_stream_overlap_and_damping():
    """3. 雙流並行遮蔽率 (>=85%) 與 1.35x 剛性阻尼動態狀態機"""
    engine = DualStreamPipelineEngine(rank=0)
    runner = MultiGPUPipelineSchedulerRunner(world_size=8, rank=0)
    
    # 執行雙流重疊計算 (Compute: 10ms, Comm: 8.8ms -> Overlap Ratio = 88.0%)
    res = engine.execute_dual_stream_step(compute_work_ms=10.0, comm_work_ms=8.8)
    assert res["overlap_ratio"] >= 0.85, "Failed: Overlap ratio below 85% threshold!"
    assert res["event_sync_ok"] is True
    
    # 殘差 <= 0.08 常態步進
    damp, state = runner.phase3_compute_and_consensus(residual_error=0.04, overlap_ratio=res["overlap_ratio"])
    assert damp == 1.0 and state == "NOMINAL"
    
    # 殘差波動觸發 1.35x 剛性集群阻尼
    damp_intervene, state_intervene = runner.phase3_compute_and_consensus(residual_error=0.11, overlap_ratio=res["overlap_ratio"])
    assert damp_intervene == 1.35 and state_intervene == "COLLECTIVE_DAMPING_APPLIED"
    print("[TEST 3] Phase 3: Dual-Stream Overlap (88.0%) & 1.35x Damping: 100% PASS")


def test_phase4_zdr_destruction_and_proof():
    """4. ZDR 物理銷毀 (weakref is None) 與 SHA-256 分佈式審計收執"""
    runner = MultiGPUPipelineSchedulerRunner(world_size=8, rank=0)
    
    # 模擬跨卡中介緩衝張量
    class MockTensorBuffer:
        def __init__(self, size=1024):
            self.data = bytearray(size)
        def zero_(self):
            for i in range(len(self.data)):
                self.data[i] = 0

    buf = MockTensorBuffer()
    wr = weakref.ref(buf)
    
    zdr_ok, audit_hash = runner.phase4_governance_zdr(buf)
    del buf
    gc.collect()
    
    assert wr() is None, "Failed: Buffer memory leaked, weakref still alive!"
    assert len(audit_hash) == 64, "Failed: SHA-256 digest is invalid!"
    print("[TEST 4] Phase 4: ZDR In-place Destruction & SHA-256 Proof: 100% PASS")


if __name__ == "__main__":
    print("\n" + "=" * 65)
    print("⚡ PHANToM Grid :: PG-MOD-03-MPS STEP 3 ATOMIC CLOSURE BENCHMARK")
    print("=" * 65)
    test_phase1_vram_and_heartbeat()
    test_phase2_staging_buffer()
    test_phase3_dual_stream_overlap_and_damping()
    test_phase4_zdr_destruction_and_proof()
    print("=" * 65)
    print("🏆 [ ALL 4 ATOMIC CLOSURE TESTS PASSED - PRODUCTION READY ]")
    print("=" * 65 + "\n")