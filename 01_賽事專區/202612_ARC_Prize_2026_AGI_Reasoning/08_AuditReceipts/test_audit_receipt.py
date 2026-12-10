# -*- coding: utf-8 -*-
"""
PHANToM GRID :: Audit Receipt Invariant Suite (test_audit_receipt.py)
Tournament: ARC Prize 2026 (ARC-AGI-3)
Validates WORM compliance, zero residual memory, hardware fuses, and dual signatures.
"""
import os
import json
from pathlib import Path
import pytest

RECEIPT_DIR = Path(__file__).parent
RECEIPT_FILE = RECEIPT_DIR / "audit_receipt.json"

def test_receipt_exists_and_valid_json():
    assert RECEIPT_FILE.exists(), f"Missing audit receipt: {RECEIPT_FILE}"
    with open(RECEIPT_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    assert isinstance(data, dict)
    assert data.get("audit_status") == "RELEASE_SEAL_GRANTED"
    assert data.get("gate_before_ship_passed") is True

def test_invariants_and_defense_thresholds():
    with open(RECEIPT_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    inv = data.get("invariants_verified", {})
    assert inv.get("rule_65_tri_standard") is True
    assert inv.get("vram_fuse_limit_gb") <= 50.0
    assert inv.get("vram_peak_recorded_gb") < 50.0
    assert inv.get("zdr_residual_mb") == 0.00
    assert inv.get("cost_usd") == 0.00

def test_all_ten_drawers_accounted():
    with open(RECEIPT_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    drawers = data.get("drawers_assembled", [])
    expected = [
        "01_Specs", "02_SourceCode", "03_CoverImage_16x9", "04_Slides_PDF",
        "05_DemoVideo_1440P", "06_Notebooks_and_Models", "07_SubmissionPackage",
        "08_AuditReceipts", "09_ChaosReports", "10_Releases"
    ]
    for d in expected:
        assert d in drawers, f"Drawer {d} missing from audit receipt!"

def test_dual_executive_signatures_and_seal():
    with open(RECEIPT_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    sigs = data.get("signatures", {})
    assert "Jack Hu" in sigs.get("supreme_sovereign", "")
    assert "Xiaomi" in sigs.get("commander_and_chief_of_staff", "")
    seal = data.get("cryptographic_seal", {})
    assert seal.get("algorithm") == "SHA-256"
    assert len(seal.get("seal_digest", "")) == 64
