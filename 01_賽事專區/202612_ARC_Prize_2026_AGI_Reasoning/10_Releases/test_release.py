# -*- coding: utf-8 -*-
"""
PHANToM GRID :: Release Audit Suite (test_release.py)
Tournament: ARC Prize 2026 (ARC-AGI-3)
Validates release archive packaging, manifest integrity, and dual executive signatures.
"""
import os
import json
import zipfile
from pathlib import Path
import pytest

RELEASES_DIR = Path(__file__).parent

def test_release_artifacts_exist():
    zip_path = RELEASES_DIR / "PHANToM_GRID_ARC_Prize_2026_Release.zip"
    manifest_path = RELEASES_DIR / "release_manifest.json"
    
    assert zip_path.exists(), f"Missing release archive: {zip_path}"
    assert manifest_path.exists(), f"Missing release manifest: {manifest_path}"
    assert zip_path.stat().st_size > 1000, "Release archive is unexpectedly small."

def test_release_manifest_contents():
    manifest_path = RELEASES_DIR / "release_manifest.json"
    with open(manifest_path, "r", encoding="utf-8") as f:
        data = json.load(f)
        
    assert data.get("tournament_id") == "16"
    assert data.get("status") == "READY_FOR_OFFICIAL_DISPATCH"
    assert data.get("gate_before_ship_status") == "PASS"
    assert "archive_sha256" in data
    assert len(data["archive_sha256"]) == 64
    
    sigs = data.get("signatures", {})
    assert "Jack Hu" in sigs.get("supreme_sovereign", "")
    assert "Xiaomi" in sigs.get("commander", "")

def test_release_zip_structure():
    zip_path = RELEASES_DIR / "PHANToM_GRID_ARC_Prize_2026_Release.zip"
    with zipfile.ZipFile(zip_path, "r") as zf:
        namelist = zf.namelist()
        assert any("01_Specs" in n for n in namelist)
        assert any("02_SourceCode" in n for n in namelist)
        assert any("07_SubmissionPackage" in n for n in namelist)
