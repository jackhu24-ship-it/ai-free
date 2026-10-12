# -*- coding: utf-8 -*-
"""
PHANTOM GRID :: ARIA TITAN (第三辦公室三大硬核閉環 :: 閉環一)
模組: test_closure.py
所屬單位: 第三辦公室 (落地模組工廠／無限 Token 苦工製造廠)
職責:
  單元等價與顯存極限熔斷測試 (Closure 1):
  1. 正常推論路徑 (Prompt ➔ Verified Logits ➔ Top-1 Token)
  2. 惡意 NaN/Inf 數值發散注入 ➔ 100% 阻斷並觸發 AssertionError / CircuitBreaker
  3. 顯存水位超過 90% (如 95% VRAM) ➔ 100% 觸發硬熔斷中斷阻斷！
"""

import os
import sys
import math
import pytest
import numpy as np

# 確保匯入路徑對齊
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(CURRENT_DIR)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)
if CURRENT_DIR not in sys.path:
    sys.path.insert(0, CURRENT_DIR)

from lifecycle_runner import (
    ComputePlaneLifecycleRunner,
    CircuitBreakerException,
    IngressBoundaryException
)
from aria_inference import PhantomInferenceEngine

def test_closure_nominal_inference():
    """
    剛性斷言 1: 正常推論路徑
    Prompt ➔ Verified Logits ➔ Top-1 Token 完整無損生成
    """
    with ComputePlaneLifecycleRunner() as runner:
        prompt = [101, 2054, 2003, 1037]
        result = runner.dispatch(prompt, simulated_vram_pct=0.35)

        # 斷言狀態與哨兵結果
        assert result["status"] == "SUCCESS", f"推論狀態異常: {result['status']}"
        assert result["sentry_passed"] is True, "Sentry 哨兵檢測未通過"
        assert result["zdr_triggered"] is False, "正常推論路徑不應觸發 ZDR 物理覆寫銷毀"

        # 斷言輸出 Logits 幾何形狀與數值有效性
        verified_sample = result["verified_sample"]
        assert isinstance(verified_sample, list) and len(verified_sample) > 0, "輸出 Logits 為空"
        for val in verified_sample:
            assert not math.isnan(val), "Logits 中出現 NaN"
            assert not math.isinf(val), "Logits 中出現 Inf"

        # 提取 Top-1 Token 並校驗
        top1_token = int(np.argmax(verified_sample))
        assert 0 <= top1_token < runner.vocab_size, f"Top-1 Token 超界: {top1_token}"
        print(f"\n[Closure 1.1 PASS] 正常推論驗證通過: Top-1 Token={top1_token}, Logits 首3項={verified_sample[:3]}")

def test_closure_nan_inf_injection_blocked():
    """
    剛性斷言 2: 惡意 NaN/Inf 數值發散注入
    100% 阻斷並觸發 AssertionError / CircuitBreaker，且啟動 ZDR 記憶體銷毀
    """
    with ComputePlaneLifecycleRunner() as runner:
        prompt = [101, 2054, 2003, 1037]

        # 2a. 惡意 NaN 注入阻斷驗證
        nan_blocked = False
        try:
            runner.dispatch(prompt, inject_anomaly="nan")
        except CircuitBreakerException as e:
            nan_blocked = True
            assert "NAN_DETECTED" in str(e) or "Phase4_Governance" in str(e), f"異常訊息不符: {e}"
        except AssertionError as e:
            nan_blocked = True
        assert nan_blocked, "惡意 NaN 注入未被阻斷！"
        assert runner.metrics["circuit_breaker_trips"] >= 1, "未記錄熔斷事件計數"
        assert runner.metrics["zdr_wipe_events"] >= 1, "未觸發 ZDR 物理銷毀覆寫"

        # 2b. 惡意 Inf 注入阻斷驗證
        inf_blocked = False
        try:
            runner.dispatch(prompt, inject_anomaly="inf")
        except CircuitBreakerException as e:
            inf_blocked = True
            assert "INF_DETECTED" in str(e) or "Phase4_Governance" in str(e), f"異常訊息不符: {e}"
        except AssertionError as e:
            inf_blocked = True
        assert inf_blocked, "惡意 Inf 注入未被阻斷！"
        print("[Closure 1.2 PASS] 惡意 NaN/Inf 數值發散 100% 阻斷並熔斷通過！")

def test_closure_vram_overlimit_circuit_breaker():
    """
    剛性斷言 3: 顯存水位超過 90% (如 95% VRAM)
    100% 觸發硬熔斷中斷阻斷！
    """
    with ComputePlaneLifecycleRunner() as runner:
        prompt = [101, 2054, 2003, 1037]
        vram_extreme = 0.95  # 模擬 95% 顯存水位

        vram_blocked = False
        try:
            runner.dispatch(prompt, simulated_vram_pct=vram_extreme)
        except CircuitBreakerException as e:
            vram_blocked = True
            assert "90%" in str(e) or "VRAM" in str(e), f"熔斷原因不符: {e}"
            assert e.stage == "Phase4_Governance"
        except AssertionError as e:
            vram_blocked = True
        
        assert vram_blocked, "95% 顯存超標未被硬熔斷阻斷！"
        assert runner.metrics["circuit_breaker_trips"] >= 1, "未記錄熔斷事件"
        assert runner.metrics["zdr_wipe_events"] >= 1, "顯存超限未觸發保護性 ZDR 銷毀"
        print("[Closure 1.3 PASS] 顯存 95% 超硬水位 100% 觸發硬熔斷阻斷通過！")

if __name__ == "__main__":
    print("=" * 65)
    print("PHANTOM GRID :: ARIA TITAN [閉環一：單元等價與顯存極限熔斷測試]")
    print("=" * 65)
    test_closure_nominal_inference()
    test_closure_nan_inf_injection_blocked()
    test_closure_vram_overlimit_circuit_breaker()
    print("=" * 65)
    print(">>> 【閉環一 100% 全綠 PASS】三大剛性斷言無瑕疵全數通過！")
    print("=" * 65)
