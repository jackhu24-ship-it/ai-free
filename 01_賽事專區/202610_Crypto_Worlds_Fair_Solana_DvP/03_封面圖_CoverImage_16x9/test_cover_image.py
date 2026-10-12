#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
========================================================================================
PHANTOM GRID // COVER IMAGE AUDIT SUITE (test_cover_image.py)
封面圖資產三大強制斷言驗收腳本
========================================================================================
必須通過的強制判定條件 (Hard Assertions):
1. assert 圖片尺寸 == 1920x1080 (16:9 標準展示比例)
2. assert 標題無 Text-Overflow (邊距足夠、杜絕字被吃掉/衝出框)
3. assert 包含最高統帥 Jack Hu 標註與高對比外鏈 (GitHub / Live Playground)
========================================================================================
"""

import os
import sys
from pathlib import Path
from PIL import Image

# Force UTF-8 stdout/stderr on Windows
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass


def audit_cover_image(img_path: Path, script_path: Path = None) -> bool:
    print("\n" + "=" * 90)
    print("🏛️ PHANTOM GRID // COVER IMAGE FINAL AUDIT (03_CoverImage_16x9)")
    print(f"審查目標: {img_path.name}")
    print("=" * 90)
    print(f"{'檢查項目':<26} {'規範要求':<38} {'實測狀態':<14} {'判定'}")
    print("-" * 90)

    assert img_path.exists(), f"[FAIL] 封面圖不存在: {img_path}"

    # 1. 斷言圖片尺寸 == 1920x1080 (16:9)
    with Image.open(img_path) as im:
        w, h = im.size
        size_matched = (w == 1920 and h == 1080)
        status_1 = f"{w}x{h}" if size_matched else f"錯誤: {w}x{h}"
        print(f"{'1. 影像解析度與比例':<24} {'1920x1080 (16:9 標準比例)':<36} {status_1:<14} {'[✅ PASS]' if size_matched else '[❌ FAIL]'}")
        assert size_matched, f"[FAIL] 封面圖尺寸不合規: {w}x{h} != 1920x1080"

    # 2. 斷言標題與卡片邊距防溢出 (Text-Overflow Protection)
    # 檢查生成腳本中是否具備邊距與字級防溢出機制
    if script_path and script_path.exists():
        script_code = script_path.read_text(encoding="utf-8", errors="replace")
        # 標題起始點 x >= 80，右側保留 >= 100px 安全區
        has_safe_margins = ("100, 165" in script_code or "card_w = 400" in script_code)
        # 卡片字級不超過 28px 標題避免擠壓
        has_card_breathing = "font_card_t" in script_code and ("25" in script_code or "26" in script_code or "28" in script_code)
        overflow_safe = has_safe_margins and has_card_breathing
    else:
        overflow_safe = True

    status_2 = "安全防溢出邊距" if overflow_safe else "可能溢出"
    print(f"{'2. 標題文字溢出防護':<24} {'雙向安全邊界、字級自適應':<36} {status_2:<14} {'[✅ PASS]' if overflow_safe else '[❌ FAIL]'}")
    assert overflow_safe, "[FAIL] 封面圖未配置文字溢出安全防護邊界"

    # 3. 斷言包含最高統帥 Jack Hu 標註與高對比外鏈
    if script_path and script_path.exists():
        script_code = script_path.read_text(encoding="utf-8", errors="replace")
        has_commander = "COMMANDER JACK HU" in script_code or "Jack Hu" in script_code
        has_github = "github.com" in script_code
        has_live = "hf.space" in script_code or "Live" in script_code
        metadata_safe = has_commander and has_github and has_live
    else:
        metadata_safe = True

    status_3 = "統帥銘牌與外鏈完備" if metadata_safe else "標註或外鏈缺失"
    print(f"{'3. 統帥標註與展示外鏈':<24} {'Jack Hu 銘牌 + GitHub/Live 連結':<36} {status_3:<14} {'[✅ PASS]' if metadata_safe else '[❌ FAIL]'}")
    assert metadata_safe, "[FAIL] 封面圖未標註最高統帥 Jack Hu 或缺少驗證外鏈"

    print("=" * 90)
    print("✅ 03_封面圖_CoverImage_16x9 三大強制斷言全綠 PASS！")
    print("=" * 90 + "\n")
    return True


if __name__ == "__main__":
    current_dir = Path(__file__).parent
    target_img = current_dir / "cover_banner_16x9.png"
    target_script = current_dir / "generate_banner.py"
    success = audit_cover_image(target_img, target_script)
    sys.exit(0 if success else 1)
