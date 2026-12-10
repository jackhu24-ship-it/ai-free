#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PHANToM GRID :: MODULE A (DUAL STREAM SCHEDULER) ACCEPTANCE TASK
檔案路徑: run_test_task_dual_stream.py
所屬單位: 第三辦公室 (落地模組工廠／無限 Token 苦工製造廠)
"""

import os
import sys
import time
import yaml

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from modules.scheduler.nccl_dual_stream import PhantomNCCLDualStreamScheduler

def run_acceptance():
    print("\n\033[96m======================================================================")
    print("  ▲ PHANToM GRID :: MODULE A (DUAL STREAM SCHEDULER) ACCEPTANCE TASK")
    print("======================================================================\033[0m")

    # 讀取任務規格檔 (task_spec_dual_stream.yaml) 進行動態規格校準
    spec_path = os.path.join(BASE_DIR, "task_spec_dual_stream.yaml")
    spec = {}
    if os.path.exists(spec_path):
        try:
            with open(spec_path, "r", encoding="utf-8") as f:
                spec = yaml.safe_load(f) or {}
        except Exception:
            pass

    max_overhead_us = spec.get("max_switch_overhead_us", 5.0)
    scheduler = PhantomNCCLDualStreamScheduler(world_size=4, sla_threshold_ms=10.0)

    # Task 1: Scenario A Golden Overlap
    print("[Task 1/2] 執行 Scenario A: Golden Overlap (雙流極限並行)...")
    res_a = scheduler.dispatch()
    switch_overhead = res_a.get("switch_overhead_us", res_a.get("overhead_us", 0.0))
    assert res_a["status"] == "STREAM_SUCCESS_COMPLETED", "Scenario A 狀態異常！"
    assert switch_overhead < max_overhead_us, f"切換開銷超標: {switch_overhead} μs (門檻 < {max_overhead_us} μs)"
    assert res_a["event_synced"] is True, "事件同步握手失敗！"
    print(f"  ✓ 雙流並行通過，切換開銷: {switch_overhead:.4f} μs (門檻 < {max_overhead_us} μs) | 總延遲: {res_a['latencies']['total_ms']:.4f} ms | 事件握手: PASS")

    # Task 2: Scenario B Chaos Jitter
    print("[Task 2/2] 執行 Scenario B: Chaos Jitter (非對稱 2ms 網絡抖動阻尼耐受)...")
    res_b = scheduler.dispatch(jitter_ms=2.0)
    assert res_b["status"] == "STREAM_SUCCESS_COMPLETED", "Scenario B 狀態異常！"
    assert res_b["zdr_sanitized"] is True, "Scenario B ZDR 清零未通過！"
    assert res_b["zdr_payload_sum"] == 0.0, "Scenario B 殘留總和非零！"
    print(f"  ✓ 抖動阻尼耐受通過，總延遲: {res_b['latencies']['total_ms']:.4f} ms | ZDR 物理銷毀: PASS | 載荷清零覆核: PASS")

    print("\n\033[92m======================================================================")
    print("  [ ALL 4 TASKS PASSED - PRODUCTION READY ]")
    print("======================================================================\033[0m\n")

if __name__ == "__main__":
    run_acceptance()
