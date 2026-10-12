# -*- coding: utf-8 -*-
"""
==============================================================================
 ARCHITECTURE : PHANTOM GRID / ARSENAL UNIT TESTS
 MODULE       : test_phantom_grid_vault.py
 TARGET       : pg-vault (TASK-017: Sovereign Fortress Guardian)
 PURPOSE      : Stage 1 Functional Verification & Cryptographic Ledger Tests
==============================================================================
"""

import os
import json
import time
import shutil
import pytest
from pathlib import Path

from tools.phantom_grid_vault.phantom_grid_vault import (
    SovereignMerkleTree,
    WriteOnceGuardian,
    DisasterRecoveryEngine,
    SovereignDualSealValidator,
    VERSION,
    VAULT_MANIFEST_NAME,
    COMMANDER_AUTHORITY
)


@pytest.fixture
def mock_vault(tmp_path):
    """Creates a sample mock vault with nested files and folders."""
    vault_dir = tmp_path / "sample_vault"
    vault_dir.mkdir(parents=True, exist_ok=True)
    
    (vault_dir / "core.py").write_text("print('core')", encoding="utf-8")
    (vault_dir / "config.json").write_text(json.dumps({"key": "val"}), encoding="utf-8")
    
    sub = vault_dir / "subfolder"
    sub.mkdir(parents=True, exist_ok=True)
    (sub / "nested.txt").write_text("nested data payload", encoding="utf-8")
    
    return vault_dir


# ==============================================================================
# 1. Sovereign Merkle Tree Tests
# ==============================================================================
def test_merkle_tree_root_determinism(mock_vault):
    """Merkle root must be 100% deterministic given same files."""
    tree1 = SovereignMerkleTree.build_tree(mock_vault)
    tree2 = SovereignMerkleTree.build_tree(mock_vault)
    assert tree1["merkle_root"] == tree2["merkle_root"]
    assert tree1["total_files"] == 3
    assert len(tree1["merkle_root"]) == 64


def test_merkle_tree_empty_directory(tmp_path):
    """Empty directory yields deterministic root."""
    empty_d = tmp_path / "empty"
    empty_d.mkdir()
    tree = SovereignMerkleTree.build_tree(empty_d)
    assert tree["total_files"] == 0
    assert tree["total_bytes"] == 0
    assert len(tree["merkle_root"]) == 64


def test_merkle_tree_ignores_git_and_pycache(mock_vault):
    """Ignored directories like .git and __pycache__ are excluded."""
    git_dir = mock_vault / ".git"
    git_dir.mkdir()
    (git_dir / "HEAD").write_text("ref: master", encoding="utf-8")

    tree = SovereignMerkleTree.build_tree(mock_vault)
    assert ".git/HEAD" not in tree["files"]
    assert tree["total_files"] == 3


# ==============================================================================
# 2. Write-Once Guardian & Sealing Tests
# ==============================================================================
def test_seal_vault_generates_manifest(mock_vault):
    """Sealing vault generates signed manifest with WORM status."""
    manifest = WriteOnceGuardian.seal_vault(mock_vault)
    manifest_p = mock_vault / VAULT_MANIFEST_NAME
    assert manifest_p.exists()
    assert manifest["status"] == "SEALED_WRITE_ONCE"
    assert manifest["authorized_by"] == COMMANDER_AUTHORITY
    assert manifest["total_files"] == 3


def test_verify_vault_integrity_success(mock_vault):
    """Untampered vault passes integrity audit 100%."""
    WriteOnceGuardian.seal_vault(mock_vault)
    res = WriteOnceGuardian.verify_vault_integrity(mock_vault)
    assert res["verified"] is True
    assert res["status"] == "VERIFIED_PERFECT"
    assert res["total_files"] == 3


def test_verify_vault_detects_content_modification(mock_vault):
    """Tampering single byte in a file triggers immediate tamper detection."""
    WriteOnceGuardian.seal_vault(mock_vault)
    
    # Tamper with core.py
    core_f = mock_vault / "core.py"
    os.chmod(core_f, 0o777)
    core_f.write_text("print('TAMPERED')", encoding="utf-8")

    res = WriteOnceGuardian.verify_vault_integrity(mock_vault)
    assert res["verified"] is False
    assert res["status"] == "TAMPER_DETECTED"
    assert "core.py" in res["tampered_files"]["modified"]


def test_verify_vault_detects_rogue_file_addition(mock_vault):
    """Adding an unauthorized file triggers tamper alert."""
    WriteOnceGuardian.seal_vault(mock_vault)
    
    # Inject rogue file
    rogue = mock_vault / "backdoor.sh"
    rogue.write_text("rm -rf /", encoding="utf-8")

    res = WriteOnceGuardian.verify_vault_integrity(mock_vault)
    assert res["verified"] is False
    assert "backdoor.sh" in res["tampered_files"]["added"]


def test_verify_vault_detects_file_deletion(mock_vault):
    """Deleting a sealed file triggers tamper alert."""
    WriteOnceGuardian.seal_vault(mock_vault)
    
    # Remove file
    f = mock_vault / "config.json"
    os.chmod(f, 0o777)
    f.unlink()

    res = WriteOnceGuardian.verify_vault_integrity(mock_vault)
    assert res["verified"] is False
    assert "config.json" in res["tampered_files"]["removed"]


# ==============================================================================
# 3. Disaster Recovery & 1-Second Restoration Tests
# ==============================================================================
def test_create_cold_snapshot(mock_vault, tmp_path):
    """Creates a standalone .pgvault archive."""
    out_snap = tmp_path / "cold_backup.pgvault"
    res = DisasterRecoveryEngine.create_cold_snapshot(mock_vault, out_snap)
    assert out_snap.exists()
    assert res["status"] == "COLD_SNAPSHOT_CREATED"
    assert res["archive_size_bytes"] > 0
    assert res["files_count"] == 3


def test_restore_lossless_under_one_second(mock_vault, tmp_path):
    """Restoring from cold snapshot completes with 100% integrity in < 1 second."""
    snap_f = tmp_path / "cold_backup.pgvault"
    DisasterRecoveryEngine.create_cold_snapshot(mock_vault, snap_f)

    dest_restore = tmp_path / "restored_vault"
    res = DisasterRecoveryEngine.restore_lossless(snap_f, dest_restore)

    assert res["status"] == "RESTORE_SUCCESSFUL"
    assert res["under_one_second"] is True
    assert (dest_restore / "core.py").read_text(encoding="utf-8") == "print('core')"
    assert (dest_restore / "subfolder" / "nested.txt").exists()
    assert res["verification"]["verified"] is True


def test_restore_overwriting_heavily_corrupted_directory(mock_vault, tmp_path):
    """Restores cleanly even when target directory is completely broken and full of garbage."""
    snap_f = tmp_path / "backup.pgvault"
    DisasterRecoveryEngine.create_cold_snapshot(mock_vault, snap_f)

    # Corrupt target directory
    corrupt_dir = tmp_path / "corrupted_target"
    corrupt_dir.mkdir(parents=True)
    (corrupt_dir / "junk.bin").write_bytes(b"\x00" * 1024)
    (corrupt_dir / "core.py").write_text("BROKEN", encoding="utf-8")

    res = DisasterRecoveryEngine.restore_lossless(snap_f, corrupt_dir)
    assert res["status"] == "RESTORE_SUCCESSFUL"
    assert not (corrupt_dir / "junk.bin").exists()
    assert (corrupt_dir / "core.py").read_text(encoding="utf-8") == "print('core')"
    assert res["verification"]["verified"] is True


def test_restore_from_directory_mirror(mock_vault, tmp_path):
    """Direct directory mirror restore without tar archive."""
    WriteOnceGuardian.seal_vault(mock_vault)
    target_mirror = tmp_path / "mirror_target"
    res = DisasterRecoveryEngine.restore_lossless(mock_vault, target_mirror)

    assert res["status"] == "RESTORE_SUCCESSFUL"
    assert res["under_one_second"] is True
    assert res["verification"]["verified"] is True


# ==============================================================================
# 4. Sovereign Dual-Seal Validation Tests
# ==============================================================================
def test_verify_commander_seal_valid(tmp_path):
    """Validates legitimate Commander Jack signature."""
    seal_file = tmp_path / "RELEASE_SEAL.json"
    seal_data = {
        "release_id": "REL-TEST-001",
        "authorized_by": "Commander Jack (PHANTOM GRID Supreme Commander)",
        "status": "SOVEREIGN_RELEASE_SEALED",
        "approved_at": "2026-10-03 11:00:00 CST"
    }
    seal_file.write_text(json.dumps(seal_data), encoding="utf-8")

    res = SovereignDualSealValidator.verify_commander_seal(seal_file)
    assert res["verified"] is True
    assert "Commander Jack" in res["signer"]


def test_verify_commander_seal_counterfeit_rejected(tmp_path):
    """Rejects unauthorized or counterfeit signature."""
    fake_seal = tmp_path / "RELEASE_SEAL.json"
    fake_seal.write_text(json.dumps({
        "authorized_by": "Unknown Hacker",
        "status": "SOVEREIGN_RELEASE_SEALED"
    }), encoding="utf-8")

    res = SovereignDualSealValidator.verify_commander_seal(fake_seal)
    assert res["verified"] is False


def test_verify_commander_seal_missing_file(tmp_path):
    """Returns not verified when seal file missing."""
    empty_dir = tmp_path / "no_seal"
    empty_dir.mkdir()
    res = SovereignDualSealValidator.verify_commander_seal(empty_dir)
    assert res["verified"] is False
    assert res["reason"] == "NO_SEAL_FILE_FOUND"
