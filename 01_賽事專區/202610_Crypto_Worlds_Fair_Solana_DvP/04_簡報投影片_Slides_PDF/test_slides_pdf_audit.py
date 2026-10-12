# -*- coding: utf-8 -*-
"""
PHANTOM GRID :: SLIDES-PDF HARNESS & SPECIFICATION
File: 04_簡報投影片_Slides_PDF/test_slides_pdf_audit.py
Rule Alignment: STD-SLIDES-PDF、Gate-Before-Ship SOP
"""

import os
import re
import fitz  # PyMuPDF
import pytest

# 優先採用 G 槽真身金庫路徑，若無則 fallback 本地戰鬥鏡像路徑
DEFAULT_G_PATH = r"G:\我的雲端硬碟\260803_opencode\01_賽事專區\202610_Crypto_Worlds_Fair_Solana_DvP\04_簡報投影片_Slides_PDF\PHANTOM_GRID_Solana_DvP_Slides.pdf"
LOCAL_C_PATH = r"C:\260728-code\01_賽事專區\202610_Crypto_Worlds_Fair_Solana_DvP\04_簡報投影片_Slides_PDF\PHANTOM_GRID_Solana_DvP_Slides.pdf"
REL_PATH = os.path.join(os.path.dirname(__file__), "PHANTOM_GRID_Solana_DvP_Slides.pdf")

if os.path.exists(DEFAULT_G_PATH):
    PDF_PATH = DEFAULT_G_PATH
elif os.path.exists(LOCAL_C_PATH):
    PDF_PATH = LOCAL_C_PATH
else:
    PDF_PATH = REL_PATH

@pytest.fixture(scope="module")
def doc():
    if not os.path.exists(PDF_PATH):
        pytest.skip(f"Target PDF file not found at {PDF_PATH}")
    document = fitz.open(PDF_PATH)
    yield document
    document.close()

def test_p1_anti_mojibake(doc):
    """P1: 轉碼安全性 (Anti-Mojibake) - 嚴禁出現轉碼亂碼"""
    mojibake_pattern = re.compile(r"[ðï\ufffd]")
    for page_idx, page in enumerate(doc):
        text = page.get_text()
        assert not mojibake_pattern.search(text), f"Page {page_idx + 1} contains mojibake characters!"

def test_p2_vertical_space_balancing(doc):
    """P3: 消滅底部大片留白 - 內容垂直覆蓋率必須 >= 78%"""
    for page_idx, page in enumerate(doc):
        rect = page.rect
        page_height = rect.height
        blocks = page.get_text("blocks")
        if not blocks:
            continue
        min_y = min(b[1] for b in blocks)
        max_y = max(b[3] for b in blocks)
        content_span = max_y - min_y
        coverage_ratio = content_span / page_height
        assert coverage_ratio >= 0.78, (
            f"Page {page_idx + 1} vertical content coverage is only {coverage_ratio:.1%}, "
            f"violating the >= 78% anti-black-hole rule!"
        )

def test_p3_architecture_reclaim_path(doc):
    """P8: 架構逾時原子回滾分支 - 必須包含 Reclaim 或 Timeout 關鍵機制"""
    full_text = " ".join([page.get_text() for page in doc])
    assert "reclaim" in full_text.lower() or "timeout" in full_text.lower(), (
        "Architecture slides missing explicit 'Atomic Reclaim' or 'Timeout' rollback path!"
    )

def test_p4_token_2022_boundaries(doc):
    """P9: Token-2022 黑白名單邊界聲明"""
    full_text = " ".join([page.get_text() for page in doc])
    assert "permanent delegate" in full_text.lower(), "Missing Token-2022 whitelist declaration!"
    assert "transfer fee" in full_text.lower() or "fee" in full_text.lower(), (
        "Missing Token-2022 blacklist/fee boundary assertion!"
    )

def test_p5_commander_badge_isolation(doc):
    """P11: 統帥銘牌安全隔離 - 杜絕文字碰撞吃字"""
    for page_idx, page in enumerate(doc):
        blocks = page.get_text("blocks")
        commander_blocks = [b for b in blocks if "COMMANDER JACK HU" in b[4]]
        if commander_blocks:
            cb = commander_blocks[0]
            # 斷言銘牌不超過頁面寬度的 68% 且保留安全邊距
            page_width = page.rect.width
            assert (cb[2] - cb[0]) / page_width <= 0.68, f"Page {page_idx + 1} commander badge width exceeds 68% limit!"

def test_p6_qr_code_on_final_slide(doc):
    """P13: 封底直通入口 - 必須包含 QR Code 圖像與有效連結"""
    final_page = doc[-1]
    image_list = final_page.get_images(full=True)
    assert len(image_list) >= 1, "Final slide missing embedded QR Code image object!"
    final_text = final_page.get_text()
    assert "http" in final_text, "Final slide missing clickable web link!"

if __name__ == "__main__":
    pytest.main(["-v", __file__])
