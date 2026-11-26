#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PHANToM GRID // SLIDES-PDF AUDIT SUITE (test_slides_pdf_audit.py)
Tournament: PayPal AI Hackathon 2026
Gate-Before-Ship SOP:
  • P1: Anti-mojibake (Zero corrupted characters)
  • P2: Vertical Content Coverage >= 78% on every page
  • P3: Explicit 'Atomic Reclaim' or 'Timeout' rollback path
  • P4: Technology boundaries (TitanPay DvP, PayPal Sandbox SDK, ASIL-D)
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
            f"Page {page_idx + 1} vertical coverage is {coverage_ratio:.1%}, strictly below 78.0% threshold!"
        )


def test_p3_atomic_reclaim_architectural_truth(doc):
    """P3: Architectural Invariant - Explicit Timeout / Atomic Reclaim rollback flow"""
    full_text = "\n".join([page.get_text() for page in doc])
    assert "reclaim" in full_text.lower(), "Pitch Deck lacks explicit Atomic Reclaim mechanics!"
    assert "timeout" in full_text.lower(), "Pitch Deck lacks explicit Timeout rollback path!"


def test_p4_technology_boundary_verification(doc):
    """P4: Technology Stack Enforcement - TitanPay, PayPal Sandbox, and ASIL-D"""
    full_text = "\n".join([page.get_text() for page in doc])
    assert "titanpay" in full_text.lower(), "Missing TitanPay core clearing protocol mention!"
    assert "paypal" in full_text.lower(), "Missing PayPal integration mention!"
    assert "asil-d" in full_text.lower(), "Missing ASIL-D determinism verification mention!"


def test_p5_commander_nameplate_isolation(doc):
    """P5: Commander Jack Hu Badge Geometry - Safe horizontal footprint"""
    for page in doc:
        blocks = page.get_text("blocks")
        for b in blocks:
            text = b[4]
            if "COMMANDER JACK HU" in text:
                block_width = b[2] - b[0]
                assert block_width <= page.rect.width * 0.68, "Commander nameplate width exceeds 68%!"


def test_p6_final_slide_embedded_qr_and_hyperlink(doc):
    """P6: Delivery Verification - Final slide must contain QR code image and repo link"""
    last_page = doc[-1]
    image_list = last_page.get_images(full=True)
    assert len(image_list) >= 1, "Final slide must embed physical QR Code image!"
    text = last_page.get_text()
    assert "github.com/jackhu24-ship-it/phantom-grid-titanpay" in text, "Final slide missing GitHub link!"


def test_p7_slide_count_invariance(doc):
    """P7: Slide Count Integrity - Exactly 10 slides required"""
    assert len(doc) == 10, f"Pitch deck must have exactly 10 slides, found {len(doc)}!"


def run_full_audit():
    print("\n" + "=" * 90)
    print("🏛️ PHANToM GRID // PITCH DECK FINAL AUDIT (04_Slides_PDF)")
    print(f"Target: {PDF_PATH.name}")
    print("=" * 90)
    document = fitz.open(str(PDF_PATH))
    test_p1_anti_mojibake(document)
    print("P1: Anti-Mojibake               [✅ PASS]")
    test_p2_vertical_space_balancing(document)
    print("P2: Vertical Space Coverage     [✅ PASS]")
    test_p3_atomic_reclaim_architectural_truth(document)
    print("P3: Atomic Reclaim Truth        [✅ PASS]")
    test_p4_technology_boundary_verification(document)
    print("P4: Tech Boundary Enforcement   [✅ PASS]")
    test_p5_commander_nameplate_isolation(document)
    print("P5: Nameplate Isolation Guard   [✅ PASS]")
    test_p6_final_slide_embedded_qr_and_hyperlink(document)
    print("P6: QR Code & Link Verification [✅ PASS]")
    test_p7_slide_count_invariance(document)
    print("P7: Slide Count Integrity (10)  [✅ PASS]")
    document.close()
    print("-" * 90)
    print("✅ 04_Slides_PDF 7/7 Hard Invariants 100% Passed. Ready for Submission!")
    print("=" * 90 + "\n")


if __name__ == "__main__":
    run_full_audit()
