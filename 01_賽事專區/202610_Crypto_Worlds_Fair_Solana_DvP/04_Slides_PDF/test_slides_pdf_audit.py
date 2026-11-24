# -*- coding: utf-8 -*-
"""
PHANTOM GRID :: SLIDES-PDF HARNESS & SPECIFICATION
File: 04_Slides_PDF/test_slides_pdf_audit.py
Rule Alignment: STD-SLIDES-PDF、Gate-Before-Ship SOP
"""

import os
import re
import fitz  # PyMuPDF
import pytest

# [English Translation Required / Standardized Comment]
PDF_PATH = os.path.join(os.path.dirname(__file__), "PHANTOM_GRID_Solana_DvP_Slides.pdf")

@pytest.fixture(scope="module")
def doc():
    if not os.path.exists(PDF_PATH):
        pytest.skip(f"Target PDF file not found at {PDF_PATH}")
    document = fitz.open(PDF_PATH)
    yield document
    document.close()

def test_p1_anti_mojibake(doc):
    """P1: Anti-Mojibake Safety - No corrupted characters permitted"""
    mojibake_pattern = re.compile(r"[ðï\ufffd]")
    for page_idx, page in enumerate(doc):
        text = page.get_text()
        assert not mojibake_pattern.search(text), f"Page {page_idx + 1} contains mojibake characters!"

def test_p2_vertical_space_balancing(doc):
    """P3: Vertical Coverage Rule - Content coverage must be >= 78%"""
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
    """P8: Timeout Atomic Reclaim - Must include Reclaim or Timeout mechanics"""
    full_text = " ".join([page.get_text() for page in doc])
    assert "reclaim" in full_text.lower() or "timeout" in full_text.lower(), (
        "Architecture slides missing explicit 'Atomic Reclaim' or 'Timeout' rollback path!"
    )

def test_p4_token_2022_boundaries(doc):
    """P9: Token-2022 Verified"""
    full_text = " ".join([page.get_text() for page in doc])
    assert "permanent delegate" in full_text.lower(), "Missing Token-2022 whitelist declaration!"
    assert "transfer fee" in full_text.lower() or "fee" in full_text.lower(), (
        "Missing Token-2022 blacklist/fee boundary assertion!"
    )

def test_p5_commander_badge_isolation(doc):
    """P11: Verified - Verified"""
    for page_idx, page in enumerate(doc):
        blocks = page.get_text("blocks")
        commander_blocks = [b for b in blocks if "COMMANDER JACK HU" in b[4]]
        if commander_blocks:
            cb = commander_blocks[0]
            # [English Translation Required / Standardized Comment]
            page_width = page.rect.width
            assert (cb[2] - cb[0]) / page_width <= 0.68, f"Page {page_idx + 1} commander badge width exceeds 68% limit!"

def test_p6_qr_code_on_final_slide(doc):
    """P13: Verified - Verified QR Code Verified"""
    final_page = doc[-1]
    image_list = final_page.get_images(full=True)
    assert len(image_list) >= 1, "Final slide missing embedded QR Code image object!"
    final_text = final_page.get_text()
    assert "http" in final_text, "Final slide missing clickable web link!"

if __name__ == "__main__":
    pytest.main(["-v", __file__])
