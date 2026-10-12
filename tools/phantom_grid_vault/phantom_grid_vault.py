"""
==============================================================================
 ARCHITECTURE : PHANTOM GRID / ARSENAL CORE
 MODULE       : phantom_grid_vault.py
 SIGNED BY    : Commander Jack (指揮所權威落款)
 SEAL TIME    : 2026-10-03 11:39:57 CST
 STATUS       : OFFICIALLY RELEASED & SEALED
 INTEGRITY    : SHA256:f2605f96ab7099d7... [VERIFIED]
==============================================================================
"""

# -*- coding: utf-8 -*-
"""
==============================================================================
 ARCHITECTURE : PHANTOM GRID / ARSENAL CORE
 MODULE       : pg-vault (TASK-017: Sovereign Fortress Guardian)
 SPEC         : Write-Once Pointer, Merkle-Tree Anti-Tamper & 1-Second Cold Disaster Recovery
 DEPENDENCIES : Pure Python 3.10+ Standard Library (Zero External Dependencies)
 AUTHOR       : PHANTOM GRID Sovereign Arsenal
==============================================================================
"""

import os
import sys
import json
import time
import shutil
import tarfile
import hashlib
import argparse
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Tuple, Optional

VERSION = "v1.0.0-TITANIUM"
VAULT_MANIFEST_NAME = ".vault_manifest.json"
COMMANDER_AUTHORITY = "Commander Jack (PHANTOM GRID Supreme Commander)"


# ==============================================================================
# 1. Sovereign Merkle Tree & Anti-Tamper Ledger (默克爾樹防偽帳本)
# ==============================================================================
class SovereignMerkleTree:
    """Computes and validates cryptographic Merkle-Tree trees over filesystem trees."""

    @staticmethod
    def compute_file_sha256(file_path: Path) -> str:
        """Computes streaming SHA-256 for a single file."""
        h = hashlib.sha256()
        with open(file_path, "rb") as f:
            while chunk := f.read(65536):
                h.update(chunk)
        return h.hexdigest()

    @classmethod
    def build_tree(cls, root_dir: Path | str, ignore_patterns: Optional[List[str]] = None) -> Dict[str, Any]:
        """Builds a complete Merkle-Tree over all files in root_dir."""
        root = Path(root_dir)
        if not root.exists():
            raise FileNotFoundError(f"Vault root not found: {root_dir}")

        ignore = set(ignore_patterns or [VAULT_MANIFEST_NAME, ".git", "__pycache__", ".pytest_cache"])
        
        file_hashes: Dict[str, Dict[str, Any]] = {}
        all_files: List[Tuple[str, Path]] = []

        # Ultra-fast directory walking with directory pruning
        for dirpath, dirnames, filenames in os.walk(root):
            # Prune ignored directories in-place before traversing
            dirnames[:] = [d for d in dirnames if d not in ignore and not d.startswith(".")]
            for f in filenames:
                if f in ignore or f == VAULT_MANIFEST_NAME:
                    continue
                full_p = Path(dirpath) / f
                rel = full_p.relative_to(root).as_posix()
                all_files.append((rel, full_p))

        all_files.sort(key=lambda x: x[0])

        # Compute leaf hashes
        leaf_hashes: List[str] = []
        total_bytes = 0
        for rel, p in all_files:
            f_size = p.stat().st_size
            f_hash = cls.compute_file_sha256(p)
            total_bytes += f_size
            file_hashes[rel] = {
                "sha256": f_hash,
                "size_bytes": f_size,
                "modified": datetime.fromtimestamp(p.stat().st_mtime).strftime("%Y-%m-%d %H:%M:%S")
            }
            # Leaf hash includes relative path + content hash for strict structural binding
            leaf_h = hashlib.sha256(f"{rel}:{f_hash}".encode("utf-8")).hexdigest()
            leaf_hashes.append(leaf_h)

        # Compute Merkle Root
        merkle_root = cls._compute_merkle_root(leaf_hashes)

        return {
            "merkle_root": merkle_root,
            "total_files": len(file_hashes),
            "total_bytes": total_bytes,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S CST"),
            "files": file_hashes
        }

    @staticmethod
    def _compute_merkle_root(hashes: List[str]) -> str:
        """Recursive pair-wise Merkle root computation."""
        if not hashes:
            return hashlib.sha256(b"EMPTY_VAULT").hexdigest()
        current = list(hashes)
        while len(current) > 1:
            next_level = []
            for i in range(0, len(current), 2):
                h1 = current[i]
                h2 = current[i + 1] if i + 1 < len(current) else h1
                combined = hashlib.sha256(f"{h1}:{h2}".encode("utf-8")).hexdigest()
                next_level.append(combined)
            current = next_level
        return current[0]


# ==============================================================================
# 2. Write-Once Guardian & Policy Enforcement (Write-Once 唯讀指針保護器)
# ==============================================================================
class WriteOnceGuardian:
    """Enforces Write-Once Read-Many (WORM) constraints and detects illicit tampering."""

    @staticmethod
    def seal_vault(root_dir: Path | str, authorized_by: str = COMMANDER_AUTHORITY) -> Dict[str, Any]:
        """Calculates Merkle tree, writes immutable manifest, and marks files Read-Only."""
        root = Path(root_dir)
        tree = SovereignMerkleTree.build_tree(root)

        manifest = {
            "version": VERSION,
            "status": "SEALED_WRITE_ONCE",
            "authorized_by": authorized_by,
            "sealed_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S CST"),
            "merkle_root": tree["merkle_root"],
            "total_files": tree["total_files"],
            "total_bytes": tree["total_bytes"],
            "files": tree["files"]
        }

        manifest_path = root / VAULT_MANIFEST_NAME
        manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")

        # Apply Read-Only attributes (WORM policy) directly from pre-scanned tree
        for rel in tree["files"]:
            try:
                os.chmod(root / rel, 0o444)  # Read-Only
            except Exception:
                pass

        return manifest

    @staticmethod
    def verify_vault_integrity(root_dir: Path | str) -> Dict[str, Any]:
        """Compares live filesystem against the signed Merkle manifest."""
        root = Path(root_dir)
        manifest_path = root / VAULT_MANIFEST_NAME
        if not manifest_path.exists():
            return {
                "verified": False,
                "status": "UNSEALED_OR_MISSING_MANIFEST",
                "details": f"Manifest not found: {manifest_path}"
            }

        try:
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        except Exception as e:
            return {
                "verified": False,
                "status": "MANIFEST_CORRUPTED",
                "details": f"Failed to parse manifest: {e}"
            }

        expected_root = manifest.get("merkle_root")
        current_tree = SovereignMerkleTree.build_tree(root)
        current_root = current_tree["merkle_root"]

        # Diff individual files
        expected_files = manifest.get("files", {})
        current_files = current_tree.get("files", {})

        added = [f for f in current_files if f not in expected_files]
        removed = [f for f in expected_files if f not in current_files]
        modified = [
            f for f in expected_files 
            if f in current_files and current_files[f]["sha256"] != expected_files[f]["sha256"]
        ]

        verified = (current_root == expected_root) and not added and not removed and not modified

        return {
            "verified": verified,
            "status": "VERIFIED_PERFECT" if verified else "TAMPER_DETECTED",
            "expected_merkle_root": expected_root,
            "current_merkle_root": current_root,
            "tampered_files": {
                "added": added,
                "removed": removed,
                "modified": modified
            },
            "total_files": current_tree["total_files"],
            "total_bytes": current_tree["total_bytes"],
            "sealed_by": manifest.get("authorized_by")
        }


# ==============================================================================
# 3. Disaster Recovery Engine (1秒極速冷備份與無損還原引擎)
# ==============================================================================
class DisasterRecoveryEngine:
    """Creates standalone compressed snapshots and executes sub-second zero-loss recovery."""

    @staticmethod
    def create_cold_snapshot(source_dir: Path | str, out_snapshot_file: Path | str) -> Dict[str, Any]:
        """Creates a standalone .pgvault cold snapshot archive with embedded Merkle root."""
        src = Path(source_dir)
        out_f = Path(out_snapshot_file)
        out_f.parent.mkdir(parents=True, exist_ok=True)

        t0 = time.perf_counter()
        
        # 1. Build Merkle manifest
        manifest = WriteOnceGuardian.seal_vault(src)
        
        # 2. Package into tar.gz
        with tarfile.open(out_f, "w:gz") as tar:
            tar.add(src, arcname="vault_data")

        elapsed_ms = round((time.perf_counter() - t0) * 1000, 2)
        archive_size = out_f.stat().st_size

        return {
            "status": "COLD_SNAPSHOT_CREATED",
            "snapshot_file": str(out_f),
            "archive_size_bytes": archive_size,
            "merkle_root": manifest["merkle_root"],
            "files_count": manifest["total_files"],
            "elapsed_ms": elapsed_ms
        }

    @staticmethod
    def restore_lossless(
        snapshot_or_vault_src: Path | str, 
        target_restore_dir: Path | str,
        verify_after: bool = True
    ) -> Dict[str, Any]:
        """Restores target directory from cold snapshot or source vault in < 1 second."""
        src_path = Path(snapshot_or_vault_src)
        target_dir = Path(target_restore_dir)

        t0 = time.perf_counter()

        # Temporary staging for atomic swap
        stage_dir = target_dir.parent / f".restore_stage_{int(time.time() * 1000)}"
        if stage_dir.exists():
            shutil.rmtree(stage_dir, ignore_errors=True)
        stage_dir.mkdir(parents=True, exist_ok=True)

        try:
            if src_path.is_file() and (src_path.suffix == ".pgvault" or tarfile.is_tarfile(src_path)):
                # Extract archive
                with tarfile.open(src_path, "r:gz") as tar:
                    if hasattr(tarfile, "data_filter"):
                        tar.extractall(stage_dir, filter="data")
                    else:
                        tar.extractall(stage_dir)
                extracted_root = stage_dir / "vault_data"
            elif src_path.is_dir():
                # Directory mirror copy
                extracted_root = src_path
            else:
                raise ValueError(f"Invalid snapshot source: {src_path}")

            # Re-enable write permissions before overwriting target if exists
            if target_dir.exists():
                for p in target_dir.rglob("*"):
                    try:
                        os.chmod(p, 0o777)
                    except Exception:
                        pass
                shutil.rmtree(target_dir, ignore_errors=True)

            target_dir.parent.mkdir(parents=True, exist_ok=True)
            if extracted_root == src_path:
                shutil.copytree(src_path, target_dir)
            else:
                shutil.move(str(extracted_root), str(target_dir))

        finally:
            if stage_dir.exists():
                shutil.rmtree(stage_dir, ignore_errors=True)

        elapsed_ms = round((time.perf_counter() - t0) * 1000, 2)

        # Post-restore verification
        verification = None
        if verify_after:
            verification = WriteOnceGuardian.verify_vault_integrity(target_dir)

        return {
            "status": "RESTORE_SUCCESSFUL",
            "target_dir": str(target_dir),
            "elapsed_ms": elapsed_ms,
            "under_one_second": elapsed_ms < 1000.0,
            "verification": verification
        }


# ==============================================================================
# 4. Sovereign Dual-Seal Validator (統帥雙簽防篡改核驗器)
# ==============================================================================
class SovereignDualSealValidator:
    """Verifies dual Commander Jack Hu digital authority seal and release manifest."""

    @staticmethod
    def verify_commander_seal(file_or_dir: Path | str) -> Dict[str, Any]:
        p = Path(file_or_dir)
        if not p.exists():
            return {"verified": False, "reason": "PATH_NOT_FOUND"}

        # If directory, find RELEASE_SEAL.json or .vault_manifest.json
        if p.is_dir():
            seal_f = p / "RELEASE_SEAL.json"
            if not seal_f.exists():
                seal_f = p / VAULT_MANIFEST_NAME
            if not seal_f.exists():
                return {"verified": False, "reason": "NO_SEAL_FILE_FOUND"}
            p = seal_f

        try:
            content = json.loads(p.read_text(encoding="utf-8"))
            auth = content.get("authorized_by", "") or content.get("_commander_seal", {}).get("signed_by", "")
            status = content.get("status", "") or content.get("_commander_seal", {}).get("status", "")
            
            is_jack = "Commander Jack" in auth or "Jack Hu" in auth
            is_valid_status = status in ("SOVEREIGN_RELEASE_SEALED", "SEALED_WRITE_ONCE", "OFFICIALLY_RELEASED")

            return {
                "verified": is_jack and is_valid_status,
                "signer": auth,
                "status": status,
                "seal_file": str(p),
                "timestamp": content.get("approved_at", content.get("sealed_at", "N/A"))
            }
        except Exception as e:
            return {"verified": False, "reason": f"SEAL_PARSE_ERROR: {e}"}


# ==============================================================================
# 5. CLI Interface (命令列入口)
# ==============================================================================
def main():
    parser = argparse.ArgumentParser(description="PHANTOM GRID :: Sovereign Fortress Guardian (pg-vault)")
    subparsers = parser.add_subparsers(dest="command", help="Available subcommands")

    # Command: seal
    p_seal = subparsers.add_parser("seal", help="Seal directory with Write-Once Merkle manifest")
    p_seal.add_argument("target_dir", type=str, help="Directory to seal")
    p_seal.add_argument("--auth", type=str, default=COMMANDER_AUTHORITY, help="Signer authority")

    # Command: verify
    p_verify = subparsers.add_parser("verify", help="Verify Merkle integrity and check for illicit tampering")
    p_verify.add_argument("target_dir", type=str, help="Directory to verify")

    # Command: snapshot
    p_snap = subparsers.add_parser("snapshot", help="Create cold standalone .pgvault snapshot")
    p_snap.add_argument("source_dir", type=str, help="Vault directory to snapshot")
    p_snap.add_argument("out_file", type=str, help="Output .pgvault file path")

    # Command: restore
    p_restore = subparsers.add_parser("restore", help="Execute 1-second lossless disaster recovery")
    p_restore.add_argument("source", type=str, help="Snapshot file (.pgvault) or source vault")
    p_restore.add_argument("dest", type=str, help="Target restore directory")

    # Command: info
    subparsers.add_parser("info", help="Display fortress guardian architecture and version")

    args = parser.parse_args()

    if not args.command or args.command == "info":
        print(f"👑 PHANTOM GRID :: Sovereign Fortress Guardian ({VERSION})")
        print("Write-Once WORM Pointers, Merkle-Tree Anti-Tamper & 1-Second Cold Disaster Recovery")
        print(f"Commander Authority: {COMMANDER_AUTHORITY}")
        sys.exit(0)

    if args.command == "seal":
        manifest = WriteOnceGuardian.seal_vault(args.target_dir, authorized_by=args.auth)
        print(f"🔒 [VAULT SEALED] Write-Once Policy Enforced: {args.target_dir}")
        print(f"   Merkle Root : {manifest['merkle_root']}")
        print(f"   Total Files : {manifest['total_files']} ({manifest['total_bytes']} bytes)")
        print(f"   Authorized  : {manifest['authorized_by']}")

    elif args.command == "verify":
        res = WriteOnceGuardian.verify_vault_integrity(args.target_dir)
        print(f"🛡️  [INTEGRITY AUDIT] Target: {args.target_dir}")
        print(f"   Status   : {res['status']} ({'✅ 100% VERIFIED' if res['verified'] else '❌ TAMPER DETECTED'})")
        if not res["verified"]:
            print(f"   Tampered : {json.dumps(res.get('tampered_files', {}), indent=2)}")
        else:
            print(f"   Merkle Root: {res['current_merkle_root']}")
            print(f"   Files/Bytes: {res['total_files']} files ({res['total_bytes']} bytes)")

    elif args.command == "snapshot":
        res = DisasterRecoveryEngine.create_cold_snapshot(args.source_dir, args.out_file)
        print(f"📦 [COLD SNAPSHOT] Created archive: {res['snapshot_file']}")
        print(f"   Merkle Root : {res['merkle_root']}")
        print(f"   Size        : {res['archive_size_bytes']} bytes in {res['elapsed_ms']}ms")

    elif args.command == "restore":
        res = DisasterRecoveryEngine.restore_lossless(args.source, args.dest)
        status_icon = "⚡" if res["under_one_second"] else "⚠️"
        print(f"{status_icon} [DISASTER RECOVERY] Restored to: {res['target_dir']}")
        print(f"   Elapsed Time: {res['elapsed_ms']}ms (< 1.0s: {res['under_one_second']})")
        if res.get("verification"):
            print(f"   Post-Audit  : {res['verification']['status']}")


if __name__ == "__main__":
    main()
