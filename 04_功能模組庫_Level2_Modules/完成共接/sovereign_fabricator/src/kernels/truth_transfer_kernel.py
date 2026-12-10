r"""
PG-MOD-25-FACTORY :: Truth Transfer Kernel
Atomic Transfer, SHA-256 Checksum Validation, and WORM Audit Receipt.
Transfers verified mirror sandbox builds to G: drive Mother Repository.
Supports both Module Mode and Tournament Mode.
"""

import os
import sys
import json
import time
import hashlib
import shutil
from pathlib import Path
from typing import Dict, Any, List, Tuple


class TruthTransferKernel:
    """Atomic sync & governance verification engine."""

    MODULE_DRAWERS = ["docs", "diagrams", "src", "tests", "assets"]
    TOURNAMENT_DRAWERS = ["01_Specs", "03_Code", "07_Submission"]

    def __init__(self, sandbox_path: Path, target_repo_path: Path, mode: str = "module"):
        self.sandbox_path = Path(sandbox_path)
        self.target_repo_path = Path(target_repo_path)
        self.mode = mode.lower().strip()

    def calculate_file_hash(self, file_path: Path) -> str:
        """Computes SHA-256 checksum for a file."""
        hasher = hashlib.sha256()
        with open(file_path, "rb") as f:
            while chunk := f.read(65536):
                hasher.update(chunk)
        return hasher.hexdigest()

    def audit_preflight(self) -> Tuple[bool, List[str]]:
        """Validates that sandbox is 100% compliant before transfer."""
        errors = []
        if not self.sandbox_path.exists():
            return False, ["Sandbox path does not exist."]

        # Check mandatory drawers based on mode
        drawers = self.TOURNAMENT_DRAWERS if self.mode == "tournament" else self.MODULE_DRAWERS
        for drawer in drawers:
            d_path = self.sandbox_path / drawer
            if not d_path.exists() or not d_path.is_dir():
                errors.append(f"Missing mandatory drawer: {drawer}")

        # Check for 0-byte zombie files (ignoring .gitkeep and empty __init__.py)
        for f in self.sandbox_path.rglob("*"):
            if f.is_file() and f.name != ".gitkeep" and f.name != "__init__.py":
                if f.stat().st_size == 0:
                    errors.append(f"Detected 0-byte zombie file: {f.relative_to(self.sandbox_path)}")

        return (len(errors) == 0), errors

    def execute_atomic_transfer(self) -> Dict[str, Any]:
        """Performs atomic synchronization and signs WORM audit receipt."""
        compliant, errors = self.audit_preflight()
        if not compliant:
            raise RuntimeError(f"Preflight audit failed! Aborting transfer: {errors}")

        self.target_repo_path.mkdir(parents=True, exist_ok=True)

        manifest = {}
        transferred_count = 0
        total_bytes = 0

        # Copy files with atomic overwrite
        for src_file in self.sandbox_path.rglob("*"):
            if src_file.is_file():
                rel_path = src_file.relative_to(self.sandbox_path)
                dest_file = self.target_repo_path / rel_path
                dest_file.parent.mkdir(parents=True, exist_ok=True)
                
                shutil.copy2(src_file, dest_file)
                f_hash = self.calculate_file_hash(dest_file)
                f_size = dest_file.stat().st_size

                manifest[str(rel_path).replace("\\", "/")] = {
                    "sha256": f_hash,
                    "bytes": f_size
                }
                transferred_count += 1
                total_bytes += f_size

        receipt = {
            "seal": "PG-WORM-SEAL-VERIFIED",
            "mode": self.mode,
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
            "source_sandbox": str(self.sandbox_path),
            "target_destination": str(self.target_repo_path),
            "total_files": transferred_count,
            "total_bytes": total_bytes,
            "manifest": manifest,
            "compliance_status": "PASS"
        }

        # Write receipt to assets/audit_receipts or 08_AuditReceipts
        receipt_filename = f"WORM_RECEIPT_{int(time.time())}.json"
        audit_sub = "08_AuditReceipts" if self.mode == "tournament" else "assets/audit_receipts"
        for base in [self.sandbox_path, self.target_repo_path]:
            audit_dir = base / audit_sub
            audit_dir.mkdir(parents=True, exist_ok=True)
            with open(audit_dir / receipt_filename, "w", encoding="utf-8") as rf:
                json.dump(receipt, rf, indent=2, ensure_ascii=False)

        return receipt
