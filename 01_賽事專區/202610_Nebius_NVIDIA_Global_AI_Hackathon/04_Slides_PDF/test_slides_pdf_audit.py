#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PHANToM GRID // SLIDES-PDF AUDIT SUITE (test_slides_pdf_audit.py)
Tournament: Nebius x NVIDIA Global AI Hackathon
Gate-Before-Ship SOP:
  • P1: Anti-mojibake (Zero corrupted characters)
  • P2: Vertical Content Coverage >= 78% on every page
  • P3: Explicit 'Atomic Reclaim' or 'Timeout' rollback path
  • P4: Technology boundaries (Nebius Token Factory, NVIDIA Nemotron, ASIL-D)
  • P5: Commander Jack Hu badge width <= 68% of page width
  • P6: Embedded QR Code image object and URL on final slide
  • P7: Exactly 10 slides
"""

import os
import re
import sys
from pathlib import Path
import fitz  # PyMuPDF
import pytest

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

PDF_PATH = Path(__file__).parent / "pitch_deck.pdf"


@pytest.fixture(scope="module")
def doc():
    if not PDF_PATH.exists():
        pytest.skip(f"Target PDF file not found at {PDF_PATH}")
    document = fitz.open(str(PDF_PATH))
    yield document
    document.close()


def test_p1_anti_mojibake(doc):
    """P1: Anti-Mojibake Safety - No corrupted characters permitted"""
    mojibake_pattern = re.compile(r"[ðï\ufffd]")
    for page_idx, page in enumerate(doc):
        text = page.get_text()
        assert not mojibake_pattern.search(text), f"Page {page_idx + 1} contains mojibake characters!"


def test_p2_vertical_space_balancing(doc):
    """P2: Vertical Coverage Rule - Content coverage must be >= 78%"""
    for page_idx, page in enumerate(doc):
        rect = page.rect
        page_height = rect.height
        blocks = page.get_text("blocks")
        assert blocks, f"Page {page_idx + 1} has no text blocks!"
        min_y = min(b[1] for b in blocks)
        max_y = max(b[3] for b in blocks)
        content_span = max_y - min_y
        coverage_ratio = content_span / page_height
        assert coverage_ratio >= 0.78, (
            f"Page {page_idx + 1} vertical content coverage is only {coverage_ratio:.1%}, "
            f"violating the >= 78% anti-black-hole rule!"
        )


def test_p3_architecture_reclaim_path(doc):
    """P3: Timeout Atomic Reclaim - Must include Reclaim or Timeout mechanics"""
    full_text = " ".join([page.get_text() for page in doc])
    assert "reclaim" in full_text.lower() or "timeout" in full_text.lower(), (
        "Architecture slides missing explicit 'Atomic Reclaim' or 'Timeout' rollback path!"
    )


def test_p4_technology_boundaries(doc):
    """P4: Technology Boundaries - Mentions Nebius, NVIDIA Nemotron, and ASIL-D"""
    full_text = " ".join([page.get_text() for page in doc]).lower()
    assert "nebius" in full_text, "Missing Nebius Token Factory technology boundary!"
    assert "nemotron" in full_text or "nvidia" in full_text, "Missing NVIDIA technology boundary!"
    assert "asil-d" in full_text, "Missing ASIL-D safety boundary!"


def test_p5_commander_badge_isolation(doc):
    """P5: Commander Badge Isolation - Width <= 68% of page width"""
    for page_idx, page in enumerate(doc):
        blocks = page.get_text("blocks")
        commander_blocks = [b for b in blocks if "COMMANDER JACK HU" in b[4]]
        if commander_blocks:
            cb = commander_blocks[0]
            page_width = page.rect.width
            badge_width_ratio = (cb[2] - cb[0]) / page_width
            assert badge_width_ratio <= 0.68, (
                f"Page {page_idx + 1} commander badge width ratio ({badge_width_ratio:.1%}) exceeds 68% limit!"
            )


def test_p6_qr_code_on_final_slide(doc):
    """P6: Final Slide QR Code & Clickable Link Verification"""
    final_page = doc[-1]
    image_list = final_page.get_images(full=True)
    assert len(image_list) >= 1, "Final slide missing embedded QR Code image object!"
    final_text = final_page.get_text()
    assert "http" in final_text, "Final slide missing clickable web link!"


def test_p7_total_slide_count(doc):
    """P7: Slide Count - Must be exactly 10 slides"""
    assert len(doc) == 10, f"Pitch deck must have exactly 10 slides, found {len(doc)}"


if __name__ == "__main__":
    pytest.main(["-v", "-s", __file__])
