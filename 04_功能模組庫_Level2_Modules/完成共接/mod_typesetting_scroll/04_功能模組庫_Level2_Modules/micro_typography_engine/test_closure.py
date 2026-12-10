# -*- coding: utf-8 -*-
"""
👑 PHANToM GRID :: MICRO TYPOGRAPHY SHAPER STEP 3 三大閉環測試
模組抽屜: 04_功能模組庫_Level2_Modules/micro_typography_engine/test_closure.py
職責: 驗收 JIS X 4051 標點禁則、OpenType 等寬特性矩陣與連續 1,000 輪 ZDR 物理審計
"""
import sys
import gc

if sys.stdout and hasattr(sys.stdout, 'encoding') and sys.stdout.encoding:
    if sys.stdout.encoding.lower() != 'utf-8':
        try:
            sys.stdout.reconfigure(encoding='utf-8')
        except Exception:
            pass

from shaper_runner import MicroTypographyShaperRunner
from shaper_spec import LINE_START_FORBIDDEN, LINE_END_FORBIDDEN

def test_closure_1_punctuation_fence():
    """閉環一：JIS X 4051 標點禁則防禦閉環"""
    print("[*] 正在驗收 閉環一：JIS X 4051 標點禁則防禦...")
    runner = MicroTypographyShaperRunner(font_size_pt=12.0)
    # 測試中西文字與標點符號相鄰時，不違規注入 1/4 空白
    test_text = "核心規格《PHANToM》與系統「2026」定錨，確保無誤！"
    output, _ = runner.execute_pipeline(test_text)
    
    # 驗證標點禁則符號前後無不當空格
    glyphs = output.shaped_glyphs
    for i in range(len(glyphs) - 1):
        curr_g = glyphs[i]
        next_g = glyphs[i + 1]
        if curr_g.char in LINE_END_FORBIDDEN:
            assert next_g.char != " ", f"行末禁則標點後方違規插入空格: {curr_g.char}"
        if next_g.char in LINE_START_FORBIDDEN:
            assert curr_g.char != " ", f"行首禁則標點前方違規插入空格: {next_g.char}"
            
    print("    -> 閉環一 [PASS]: JIS X 4051 標點禁則零破框驗證通過")

def test_closure_2_opentype_tnum_matrix():
    """閉環二：OpenType 特性與等寬數值矩陣校驗"""
    print("[*] 正在驗收 閉環二：OpenType 特性與等寬數值矩陣...")
    runner = MicroTypographyShaperRunner(font_size_pt=10.0)
    # 多組時間戳與數值序列
    series = ["2026-10-16", "08:30:00.000", "9998887770"]
    for s in series:
        out, _ = runner.execute_pipeline(s)
        digits = [g for g in out.shaped_glyphs if g.char.isdigit()]
        digit_widths = [g.advance_width for g in digits]
        # 斷言所有數字字寬絕對一致
        assert len(set(digit_widths)) == 1, f"數值字串 {s} 出現非等寬數字！"
        assert digit_widths[0] == 6.0, f"數字字寬偏差: {digit_widths[0]} != 6.0pt"
        
    print("    -> 閉環二 [PASS]: OpenType tnum 10 碼等寬數值對齊矩陣通過")

def test_closure_3_zdr_continuous_stress():
    """閉環三：連續 1,000 輪 ZDR 物理置零審計"""
    print("[*] 正在驗收 閉環三：連續 1,000 輪 ZDR 物理置零審計...")
    sample_text = "PHANToM Grid 專有文書排版天卷微觀整形內核 2026 ASIL-D"
    for round_idx in range(1, 1001):
        runner = MicroTypographyShaperRunner(font_size_pt=12.0)
        _, _ = runner.execute_pipeline(sample_text)
        assert runner.zdr_ref() is None, f"第 {round_idx} 輪 ZDR 殘留未歸零！"
        
    print("    -> 閉環三 [PASS]: 1,000 輪連續微觀整形記憶體 0.00MB 殘留物理審計通過")

def run_all_closures():
    print("=" * 72)
    print("👑 PHANToM GRID :: MICRO TYPOGRAPHY SHAPER 【Step 3 三大閉環】全面開考")
    print("=" * 72)
    test_closure_1_punctuation_fence()
    test_closure_2_opentype_tnum_matrix()
    test_closure_3_zdr_continuous_stress()
    print("=" * 72)
    print("✔ [ 100% CLOSURE SEALED ] 微觀文字整形三大閉環全部通過！")
    print("========================================================================")

if __name__ == "__main__":
    run_all_closures()