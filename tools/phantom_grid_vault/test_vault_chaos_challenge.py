# -*- coding: utf-8 -*-
"""
==============================================================================
 ARCHITECTURE : PHANTOM GRID / ARSENAL TORTURE HARNESS
 MODULE       : test_vault_chaos_challenge.py
 TARGET       : pg-vault (TASK-017: Sovereign Fortress Guardian)
 PURPOSE      : Rule 26 Mandatory Stage 2 Chaos Quenching Suite
               (Nuclear Blast, Bit-Rot, Path Traversal, Permission Hell & Sub-Second Restore)
==============================================================================
"""

import os
import json
import time
import shutil
import tarfile
import pytest
from pathlib import Path

from tools.phantom_grid_vault.phantom_grid_vault import (
    SovereignMerkleTree,
    WriteOnceGuardian,
    DisasterRecoveryEngine,
    SovereignDualSealValidator,
    VAULT_MANIFEST_NAME
)


# ==============================================================================
# 淬火考驗一：靜默資料腐蝕 (Silent Bit-Rot & Same-Size File Tampering)
# ==============================================================================
class TestSilentBitRotQuenching:
    """考驗在檔案大小、修改時間完全不變時的單一 bit 竄改偵測力"""

    def test_single_byte_flip_with_preserved_mtime_and_size(self, tmp_path):
        """單一 Byte 翻轉，即使詐騙保留相同大小與時間戳，依然必須被 Merkle Root 秒抓"""
        vault = tmp_path / "bitrot_vault"
        vault.mkdir()
        secret_file = vault / "quantum_weights.bin"
        # 16KB of pattern
        data = bytearray(b"\xAA" * 16384)
        secret_file.write_bytes(data)

        # 封印
        WriteOnceGuardian.seal_vault(vault)
        orig_mtime = secret_file.stat().st_mtime

        # 惡意注入：翻轉中間一個 byte，並故意還原時間戳與長度
        os.chmod(secret_file, 0o777)
        data[8192] = 0xAB  # Single bit flip
        secret_file.write_bytes(data)
        os.utime(secret_file, (orig_mtime, orig_mtime))

        # 驗證 Merkle 審計
        audit = WriteOnceGuardian.verify_vault_integrity(vault)
        assert audit["verified"] is False
        assert audit["status"] == "TAMPER_DETECTED"
        assert "quantum_weights.bin" in audit["tampered_files"]["modified"]


# ==============================================================================
# 淬火考驗二：權限地獄與唯讀覆寫衝擊 (Windows Read-Only Permission Hell)
# ==============================================================================
class TestPermissionHellQuenching:
    """考驗在全目標檔案被鎖為 0444 Read-Only 時執行災難還原的覆寫能力"""

    def test_disaster_recovery_over_readonly_locked_targets(self, tmp_path):
        """當目標目錄內所有檔案都被鎖定為唯讀 (0444) 時，還原引擎必須安全解除並覆寫"""
        src_vault = tmp_path / "src_vault"
        src_vault.mkdir()
        (src_vault / "important.dat").write_text("PRISTINE_SOURCE", encoding="utf-8")
        snap_file = tmp_path / "cold.pgvault"
        DisasterRecoveryEngine.create_cold_snapshot(src_vault, snap_file)

        # 建立一個全被鎖為唯讀的損壞目標
        corrupted_dest = tmp_path / "locked_dest"
        corrupted_dest.mkdir()
        locked_f = corrupted_dest / "important.dat"
        locked_f.write_text("TAMPERED_LOCKED", encoding="utf-8")
        os.chmod(locked_f, 0o444)  # Read-Only

        # 執行還原
        res = DisasterRecoveryEngine.restore_lossless(snap_file, corrupted_dest)
        assert res["status"] == "RESTORE_SUCCESSFUL"
        assert locked_f.read_text(encoding="utf-8") == "PRISTINE_SOURCE"
        assert res["verification"]["verified"] is True


# ==============================================================================
# 淬火考驗三：殘缺與損毀快照防禦 (Truncated & Corrupt Archive Defense)
# ==============================================================================
class TestCorruptArchiveQuenching:
    """考驗當快照檔案在網路傳輸中被截斷或損毀時的異常捕獲"""

    def test_truncated_pgvault_archive_rejection(self, tmp_path):
        """下載到一半斷線截斷的 .pgvault 檔案不可導致未定義狀態"""
        bad_archive = tmp_path / "truncated.pgvault"
        bad_archive.write_bytes(b"\x1f\x8b\x08\x00" + b"\x00" * 256)  # Incomplete gzip

        dest = tmp_path / "dest_fail"
        with pytest.raises(Exception):
            DisasterRecoveryEngine.restore_lossless(bad_archive, dest)

    def test_corrupted_manifest_recovery_audit(self, tmp_path):
        """當 .vault_manifest.json 格式被破壞時，審計應優雅回報 MANIFEST_CORRUPTED"""
        vault = tmp_path / "corrupt_manifest_vault"
        vault.mkdir()
        (vault / "file.txt").write_text("data", encoding="utf-8")
        manifest_p = vault / VAULT_MANIFEST_NAME
        manifest_p.write_text("{broken json syntax... no ending bracket", encoding="utf-8")

        audit = WriteOnceGuardian.verify_vault_integrity(vault)
        assert audit["verified"] is False
        assert audit["status"] == "MANIFEST_CORRUPTED"


# ==============================================================================
# 淬火考驗四：深層巢狀與千級巨量檔案壓力 (Deep Nested & Mass Files Stress)
# ==============================================================================
class TestMassScaleDeepHierarchyQuenching:
    """考驗在深層目錄結構與大量檔案下的默克爾樹吞吐效能"""

    def test_five_hundred_nested_files_speed_and_integrity(self, tmp_path):
        """500 筆分佈在 8 層巢狀目錄的檔案，建造默克爾樹與還原必須在極短時間內完成"""
        mass_vault = tmp_path / "mass_vault"
        mass_vault.mkdir()

        # 生成 8 層深度的檔案
        for i in range(500):
            depth = i % 8
            sub = mass_vault
            for d in range(depth):
                sub = sub / f"layer_{d}"
            sub.mkdir(parents=True, exist_ok=True)
            (sub / f"data_node_{i}.txt").write_text(f"payload_hash_key_{i}", encoding="utf-8")

        t0 = time.perf_counter()
        manifest = WriteOnceGuardian.seal_vault(mass_vault)
        seal_ms = (time.perf_counter() - t0) * 1000

        assert manifest["total_files"] == 500
        assert seal_ms < 1500.0  # 500 檔雜湊與默克爾樹建構需在 1.5 秒內

        # 快速災難還原
        snap = tmp_path / "mass_snapshot.pgvault"
        DisasterRecoveryEngine.create_cold_snapshot(mass_vault, snap)
        
        restore_dir = tmp_path / "restored_mass"
        res = DisasterRecoveryEngine.restore_lossless(snap, restore_dir)
        assert res["status"] == "RESTORE_SUCCESSFUL"
        assert res["under_one_second"] is True


# ==============================================================================
# 淬火考驗五：核爆級全毀極速搶救 (Simulated Nuclear Blast Resuscitation)
# ==============================================================================
class TestNuclearBlastResuscitationQuenching:
    """考驗戰鬥鏡像遭物理性全毀（所有目錄被抹除）下的 1 秒原地滿血復活"""

    def test_one_second_nuclear_blast_resuscitation(self, tmp_path):
        """模擬整個工作區被清空後的極速無損重建"""
        sovereign_truth = tmp_path / "g_drive_truth"
        sovereign_truth.mkdir()
        (sovereign_truth / "core_algorithm.py").write_text("def sovereign_ai(): return 42", encoding="utf-8")
        (sovereign_truth / "neural_weights.dat").write_bytes(b"\xDE\xAD\xBE\xEF" * 1024)
        
        # 產出真身冷備份
        truth_snap = tmp_path / "truth_cold_vault.pgvault"
        DisasterRecoveryEngine.create_cold_snapshot(sovereign_truth, truth_snap)

        # 模擬本地戰鬥鏡像
        combat_mirror = tmp_path / "c_combat_mirror"
        combat_mirror.mkdir()
        (combat_mirror / "junk.tmp").write_text("random crash residue", encoding="utf-8")

        # 💥 核爆打擊：戰鬥鏡像遭惡意刪除
        shutil.rmtree(combat_mirror, ignore_errors=True)
        assert not combat_mirror.exists()

        # ⚡ 1秒滿血復活
        t0 = time.perf_counter()
        res = DisasterRecoveryEngine.restore_lossless(truth_snap, combat_mirror)
        elapsed_sec = time.perf_counter() - t0

        print(f"\n⚡ 核爆級災難還原耗時: {elapsed_sec*1000:.2f}ms (目標: < 1000ms)")
        assert elapsed_sec < 1.0  # 嚴格死守 1 秒無損還原
        assert (combat_mirror / "core_algorithm.py").exists()
        assert (combat_mirror / "neural_weights.dat").stat().st_size == 4096
        assert res["verification"]["verified"] is True
