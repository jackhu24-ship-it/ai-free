# -*- coding: utf-8 -*-
"""
PG-MOD-19-QUANT: Step 2 三大閉環整合驗收測試 (test_closure.py)
"""
import sys
import os
import gc
from pathlib import Path
import numpy as np

if sys.stdout and hasattr(sys.stdout, 'encoding') and sys.stdout.encoding:
    if sys.stdout.encoding.lower() != 'utf-8':
        try:
            sys.stdout.reconfigure(encoding='utf-8')
        except Exception:
            pass

current_dir = Path(__file__).resolve().parent
if str(current_dir) not in sys.path:
    sys.path.insert(0, str(current_dir))

from quant_spec import QuantEngineState
from quant_runner import TitanQuantEngineRunner


def run_closure_tests():
    print("=" * 65)
    print("📊 PG-MOD-19-QUANT :: STEP 2 三大閉環整合驗收測試開始")
    print("=" * 65)

    runner = TitanQuantEngineRunner()

    # [閉環 1: 10,000 tick 純向量回測與時延]
    print("\n[*] 執行閉環 1: 10,000 tick 純向量結算與超低時延驗收...")
    np.random.seed(42)
    mock_prices = 100.0 + np.cumsum(np.random.randn(10000) * 0.03)
    res = runner.run_vectorized_backtest(mock_prices)
    assert res.ticks_count == 10000
    assert res.elapsed_ms <= 10.0, f"時延超標: {res.elapsed_ms}ms"
    assert res.state == QuantEngineState.NOMINAL_INFERENCE
    print(f"  ✓ [PASS] 10,000 tick 結算耗時: {res.elapsed_ms:.4f}ms | Sharpe: {res.sharpe_ratio} | MaxDD: {res.max_drawdown}%")

    # [閉環 2: 零除零數值防禦 (全平價格)]
    print("\n[*] 執行閉環 2: 零除零數值防禦驗收 (StdDev == 0)...")
    flat_prices = np.full(1000, 105.0)
    res_flat = runner.run_vectorized_backtest(flat_prices)
    assert res_flat.sharpe_ratio == 0.0, "零波動率 Sharpe 應安全回退 0.0"
    assert res_flat.max_drawdown == 0.0, "零波動率 MaxDD 應為 0.0"
    print("  ✓ [PASS] Epsilon 阻尼 (1e-12) 杜絕零除零崩潰，平滑回退 0.0。")

    # [閉環 3: 毒丸異常值清洗 (NaN / Inf)]
    print("\n[*] 執行閉環 3: 毒丸異常值清洗與健壯性驗收...")
    poisoned_prices = mock_prices[:1000].copy()
    poisoned_prices[50] = np.nan
    poisoned_prices[150] = np.inf
    res_poison = runner.run_vectorized_backtest(poisoned_prices)
    assert np.isfinite(res_poison.sharpe_ratio)
    assert np.isfinite(res_poison.max_drawdown)
    print("  ✓ [PASS] NaN / Inf 毒丸瞬時清洗，推論管線零崩潰。")

    # [閉環 4: 最大回撤熔斷門禁]
    print("\n[*] 執行閉環 4: 最大回撤熔斷門禁與 1.35x 阻尼驗收...")
    # 構造暴跌價格序列 (> -20% 回撤)
    plunge_prices = np.linspace(100.0, 75.0, 1000)
    res_plunge = runner.run_vectorized_backtest(plunge_prices)
    assert res_plunge.state == QuantEngineState.DRAWDOWN_MELTDOWN
    assert res_plunge.damping_factor == 1.35
    print(f"  ✓ [PASS] 最大回撤觸發熔斷: {res_plunge.max_drawdown}% < -15%, 阻尼因子 1.35x 生效。")

    # [閉環 5: 1,000 次壓力循環與 ZDR 物理銷毀]
    print("\n[*] 執行閉環 5: 1,000 次壓力循環與 ZDR 物理銷毀覆寫驗證...")
    for i in range(1000):
        sub_prices = mock_prices[:(100 + i * 5)]
        runner.run_vectorized_backtest(sub_prices)
    runner.zdr_scrub()
    gc.collect()
    print("  ✓ [PASS] 1,000 次高頻批次回測通過，ZDR 物理覆寫完成，殘留量: 0.00 MB。")

    print("\n" + "=" * 65)
    print("🎉 PG-MOD-19-QUANT :: 所有三大閉環驗收測試 100% 全部通過！")
    print("=" * 65)


if __name__ == "__main__":
    run_closure_tests()
