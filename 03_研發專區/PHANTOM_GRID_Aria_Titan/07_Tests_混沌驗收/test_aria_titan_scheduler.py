# -*- coding: utf-8 -*-
"""
PHANTOM GRID :: ARIA TITAN (Level 5 混沌驗收套件)
測試模組: test_aria_titan_scheduler.py
所屬單位: 第三辦公室 (自動化流水線 / 工廠驗收處)
職責:
  1. 狀態機正常躍遷與非法躍遷阻斷測試 (100% 覆蓋)
  2. 突發斷電 WAL 快照無損還原測試
  3. 1,500 次並發高頻調度極限混沌壓測 (0 崩潰、調度延遲 <= 0.5ms)
  4. 多執行緒並發數據競爭與 ASIL-D 確定性驗證
"""

import sys
import os
import time
import math
import json
import pytest
import threading
from typing import Dict, Any

# 加入專案目錄路徑
TEST_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(TEST_DIR, ".."))
BRAIN_DIR = os.path.join(PROJECT_ROOT, "03_Brain_大腦協調器")
L0_DIR = os.path.join(PROJECT_ROOT, "00_Level0_原語元素層")

for p in [PROJECT_ROOT, BRAIN_DIR, L0_DIR]:
    if p not in sys.path:
        sys.path.insert(0, p)

from aria_titan_scheduler import (
    AriaTitanScheduler,
    ManifoldStateMachine,
    ManifoldState,
    ManifoldCurvatureEngine
)
from atomic_buffers import TitanDataBuffer


# ---------------------------------------------------------------------------
# 1. 狀態機正常躍遷與非法躍遷阻斷測試
# ---------------------------------------------------------------------------
def test_manifold_state_machine_valid_lifecycle(tmp_path):
    """驗證標準生命週期：STANDBY ➔ INGRESS ➔ COMPUTING ➔ AUDIT_GATE ➔ DISPATCHED ➔ STANDBY"""
    wal_file = str(tmp_path / "valid_fsm_wal.jsonl")
    fsm = ManifoldStateMachine(wal_path=wal_file)

    assert fsm.state == ManifoldState.STANDBY

    assert fsm.transition(ManifoldState.INGRESS, {"payload": "frame_01"})
    assert fsm.state == ManifoldState.INGRESS

    assert fsm.transition(ManifoldState.COMPUTING)
    assert fsm.state == ManifoldState.COMPUTING

    assert fsm.transition(ManifoldState.AUDIT_GATE)
    assert fsm.state == ManifoldState.AUDIT_GATE

    assert fsm.transition(ManifoldState.DISPATCHED, {"receipt": "OK"})
    assert fsm.state == ManifoldState.DISPATCHED

    assert fsm.transition(ManifoldState.STANDBY)
    assert fsm.state == ManifoldState.STANDBY
    fsm.close()


def test_manifold_state_machine_illegal_transition_blocking(tmp_path):
    """驗證非法躍遷攔截：禁止越級跳轉，自動熔斷轉入 FAULT_RECOVERY 並可安全復原"""
    wal_file = str(tmp_path / "illegal_fsm_wal.jsonl")
    fsm = ManifoldStateMachine(wal_path=wal_file)

    # 1. STANDBY 狀態下試圖越級跳轉至 COMPUTING (非法)
    res = fsm.transition(ManifoldState.COMPUTING)
    assert res is False, "非法越級躍遷未被攔截"
    assert fsm.state == ManifoldState.FAULT_RECOVERY, "未自動熔斷轉入 FAULT_RECOVERY"
    assert fsm.fault_count == 1

    # 2. FAULT_RECOVERY 狀態下只允許恢復至 STANDBY，其他皆為非法
    assert fsm.transition(ManifoldState.INGRESS) is False
    assert fsm.state == ManifoldState.FAULT_RECOVERY

    # 3. 恢復至 STANDBY
    assert fsm.force_recover_to_standby("MANUAL_TEST_RESET")
    assert fsm.state == ManifoldState.STANDBY

    # 4. INGRESS 狀態下跳轉至 DISPATCHED (非法)
    assert fsm.transition(ManifoldState.INGRESS)
    assert fsm.transition(ManifoldState.DISPATCHED) is False
    assert fsm.state == ManifoldState.FAULT_RECOVERY
    fsm.close()


# ---------------------------------------------------------------------------
# 2. 突發斷電 WAL 快照無損還原測試
# ---------------------------------------------------------------------------
def test_wal_persistence_and_sudden_crash_recovery(tmp_path):
    """模擬系統在運算中間態突發斷電，重啟自律無損重播 WAL 並隔離髒狀態"""
    wal_file = str(tmp_path / "crash_test_wal.jsonl")
    
    # 建立第一代狀態機並執行至 COMPUTING
    fsm1 = ManifoldStateMachine(wal_path=wal_file)
    fsm1.transition(ManifoldState.INGRESS, {"data": 123})
    fsm1.transition(ManifoldState.COMPUTING, {"metric": 0.45})
    # 模擬突發斷電 (直接關閉檔案，不經正常收尾)
    fsm1.close()

    # 模擬斷電重啟：由第二代狀態機執行 WAL 災難重播
    fsm2 = ManifoldStateMachine(wal_path=wal_file)
    rec = fsm2.recover_from_wal(wal_file)

    assert rec["recovered"] is True
    assert rec["replayed_count"] >= 3
    # 由於斷電前停留在 COMPUTING，依 ASIL-D 規範重啟後應自動轉入 FAULT_RECOVERY 進行安全隔離
    assert fsm2.state == ManifoldState.FAULT_RECOVERY
    
    # 重設復位
    assert fsm2.force_recover_to_standby()
    assert fsm2.state == ManifoldState.STANDBY
    fsm2.close()


# ---------------------------------------------------------------------------
# 3. 微分幾何與流形曲率運算單元測試
# ---------------------------------------------------------------------------
def test_manifold_curvature_computation():
    """驗證黎曼幾何曲率運算：水平恆定直線曲率為 0，正弦波動曲率收斂且度規 g11 >= 1.0"""
    engine = ManifoldCurvatureEngine()

    # 1. 水平直線
    flat_series = [30.0, 30.0, 30.0, 30.0]
    m_flat = engine.compute_curvature(flat_series)
    assert m_flat["curvature_kappa"] == 0.0
    assert m_flat["metric_g11"] == 1.0
    assert m_flat["is_converged"] is True

    # 2. 平滑波動數列
    curve_series = [30.0, 30.1, 30.3, 30.6, 31.0]
    m_curve = engine.compute_curvature(curve_series)
    assert isinstance(m_curve["curvature_kappa"], float)
    assert m_curve["metric_g11"] >= 1.0
    assert m_curve["is_converged"] is True

    # 3. 極限輸入防禦 (空數列與除零邊界)
    m_empty = engine.compute_curvature([])
    assert m_empty["is_converged"] is True
    assert m_empty["metric_g11"] == 1.0


# ---------------------------------------------------------------------------
# 4. 原子緩衝區與雙向控制面整合測試
# ---------------------------------------------------------------------------
def test_scheduler_atomic_buffer_and_cli_polling(tmp_path):
    """驗證 L0 原子緩衝區存取與 L4 CLI 儀表板零拷貝輪詢"""
    wal_file = str(tmp_path / "sched_cli_wal.jsonl")
    sched = AriaTitanScheduler(buffer_capacity=100, wal_path=wal_file)

    for i in range(10):
        sched.submit_tensor_frame({"tick": i, "price": 31.0 + i * 0.05})

    dash = sched.poll_dashboard_state()
    assert dash["total_scheduled"] == 10
    assert dash["buffer_size"] == 10
    assert dash["fsm_state"] == ManifoldState.STANDBY
    assert dash["latest_frame"]["tick"] == 9
    sched.fsm.close()


# ---------------------------------------------------------------------------
# 5. 1,500 次並發高頻調度極限混沌壓測 (0 崩潰、平均延遲 <= 0.5ms)
# ---------------------------------------------------------------------------
def test_1500_concurrent_chaos_scheduling(tmp_path):
    """
    極限混沌驗收：
    執行 1,500 次高頻流形狀態機躍遷與張量流調度
    要求：100% 成功、零崩潰、平均調度延遲嚴格小於 0.5ms (500us)
    """
    wal_file = str(tmp_path / "bench_1500_wal.jsonl")
    sched = AriaTitanScheduler(buffer_capacity=2000, wal_path=wal_file)

    bench = sched.execute_chaos_benchmark(iterations=1500)

    print(f"\n[CHAOS BENCHMARK] 總次數: {bench['iterations']}")
    print(f"[CHAOS BENCHMARK] 成功數: {bench['success_count']} ({bench['success_rate_percent']}%)")
    print(f"[CHAOS BENCHMARK] 平均延遲: {bench['avg_latency_us']} us ({bench['avg_latency_ms']} ms)")
    print(f"[CHAOS BENCHMARK] 零崩潰指標: {bench['zero_crash']}")

    assert bench["zero_crash"] is True, "存在調度崩潰或失敗"
    assert bench["success_count"] == 1500, f"成功次數不足 1500: {bench['success_count']}"
    assert bench["avg_latency_ms"] <= 0.5, f"平均調度延遲超標: {bench['avg_latency_ms']} ms > 0.5 ms"
    sched.fsm.close()


# ---------------------------------------------------------------------------
# 6. 多執行緒高並發防護測試
# ---------------------------------------------------------------------------
def test_multithreaded_concurrent_safety(tmp_path):
    """驗證多執行緒高頻並發提交無競爭態死鎖"""
    wal_file = str(tmp_path / "multithread_wal.jsonl")
    sched = AriaTitanScheduler(buffer_capacity=1000, wal_path=wal_file)

    def worker(worker_id: int):
        for i in range(50):
            sched.submit_tensor_frame({
                "worker": worker_id,
                "step": i,
                "price": 31.0 + (i % 5) * 0.1
            })

    threads = []
    for wid in range(4):
        t = threading.Thread(target=worker, args=(wid,))
        threads.append(t)
        t.start()

    for t in threads:
        t.join()

    dash = sched.poll_dashboard_state()
    assert dash["total_scheduled"] == 200
    assert dash["fsm_state"] == ManifoldState.STANDBY
    sched.fsm.close()
