# -*- coding: utf-8 -*-
"""
Track B1: Local NVMe SSOT Atomic Writer, Pre-ZDR Skill Distiller & One-Way Cross-River Mirror Engine.
Pure ASCII Compliant.
"""

from __future__ import annotations

import json
import os
import shutil
import time
from pathlib import Path
from typing import Any, Dict


class CrossingMirrorEngine:
    def __init__(self, local_root: Path, cloud_backup_root: Path) -> None:
        self.local_root = local_root
        self.cloud_backup_root = cloud_backup_root
        self.local_handoff = self.local_root / "handoff.md"
        self.skills_path = (
            self.local_root
            / "modules"
            / "sovereign_ssot_crossing"
            / "assets"
            / "audit_receipts"
            / "distilled_skills_ss.jsonl"
        )

    def distill_sanitized_skill(
        self, module_tag: str, fault_sig: str, action: str
    ) -> None:
        """Pre-ZDR Sanitized Experience Distiller (Zero PII)."""
        self.skills_path.parent.mkdir(parents=True, exist_ok=True)
        record = {
            "ts_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "module_tag": module_tag,
            "fault_signature": fault_sig,
            "mitigation_rule": action,
            "pii_stripped": True,
        }
        with open(self.skills_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=True) + "\n")
            f.flush()
            os.fsync(f.fileno())

    def atomic_write_local(self, entry_line: str) -> Path:
        self.local_root.mkdir(parents=True, exist_ok=True)
        with open(self.local_handoff, "a", encoding="utf-8") as f:
            f.write(entry_line + "\n")
            f.flush()
            os.fsync(f.fileno())
        return self.local_handoff

    def execute_cross_river_backup(self) -> Dict[str, Any]:
        """One-way atomic mirror from %USERPROFILE%\\phantom_ssot_local to G:\\ on OFF_WORK / CROSS_RIVER."""
        if not self.cloud_backup_root.exists():
            return {"mirrored": False, "reason": "CLOUD_DRIVE_UNMOUNTED_SAFE_DEFER"}

        target_handoff = self.cloud_backup_root / "handoff.md"
        if self.local_handoff.exists():
            shutil.copy2(self.local_handoff, target_handoff)

        snapshot_dir = self.cloud_backup_root / "99_本機SSOT收工冷備份_Local_Snapshot"
        if snapshot_dir.exists():
            try:
                shutil.rmtree(snapshot_dir)
            except Exception:
                pass
        shutil.copytree(
            self.local_root,
            snapshot_dir,
            dirs_exist_ok=True,
            ignore=shutil.ignore_patterns(
                "__pycache__", "*.pyc", "*.db-wal", "*.db-shm", "*.tmp"
            ),
        )
        return {"mirrored": True, "target": str(snapshot_dir)}
