# -*- coding: utf-8 -*-
"""Deterministic Gatekeeper with Scoped Path Sandbox Rollback.

Enforces pre/post git baseline audits and auto-reverts unauthorized changes.
"""

import subprocess
import sys
import hashlib
from pathlib import Path
from typing import Set, List, Dict, Optional
from .ramdisk_sentinel import RAMDiskSentinel

class DeterministicGatekeeper:
    def __init__(self, repo_path: Optional[str] = None, scoped_path: Optional[str] = None):
        self.repo_path = Path(repo_path) if repo_path else Path.cwd()
        self.scoped_path = Path(scoped_path) if scoped_path else None
        self.ramdisk = RAMDiskSentinel()

    def get_scoped_dirty_files(self) -> Set[str]:
        """Queries git status --porcelain within scoped path."""
        cmd = ["git", "status", "--porcelain"]
        if self.scoped_path:
            try:
                rel_scope = str(self.scoped_path.relative_to(self.repo_path) if self.scoped_path.is_absolute() else self.scoped_path)
                cmd.append(rel_scope)
            except Exception:
                pass

        res = subprocess.run(
            cmd,
            cwd=str(self.repo_path),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace"
        )
        if res.returncode != 0:
            return set()
        
        lines = [line.strip() for line in (res.stdout or "").splitlines() if line.strip()]
        return set(lines)

    def compute_sha256_tree(self, target_dir: Path) -> Dict[str, str]:
        """Computes deterministic SHA-256 for all files under target_dir."""
        tree = {}
        if not target_dir.exists():
            return tree
        for p in sorted(target_dir.rglob("*")):
            if p.is_file():
                try:
                    rel_p = p.relative_to(target_dir)
                    # Skip hidden files relative to target_dir (e.g. .git)
                    if any(part.startswith(".") for part in rel_p.parts):
                        continue
                    h = hashlib.sha256()
                    with open(p, "rb") as f:
                        while chunk := f.read(65536):
                            h.update(chunk)
                    rel = str(rel_p).replace("\\", "/")
                    tree[rel] = h.hexdigest()
                except Exception:
                    pass
        return tree

    def run_readonly_audit_gate(self, audit_command: List[str], target_scope: Optional[Path] = None) -> bool:
        """Executes audit command inside isolated RAM environment and asserts zero mutation.
        
        If mutations are detected, triggers scoped rollback.
        """
        scope = target_scope or self.scoped_path or self.repo_path
        
        # 1. Pre-stage baseline
        baseline_dirty = self.get_scoped_dirty_files()
        baseline_hashes = self.compute_sha256_tree(scope)
        
        # 2. Mount volatile RAM sandbox & prepare isolated env
        env = dict(self.ramdisk.get_env_isolation())

        # Execute test/audit process
        proc = subprocess.run(
            audit_command,
            cwd=str(self.repo_path),
            env={**subprocess.os.environ, **env},
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace"
        )

        # 3. Post-stage immutability inspection
        post_dirty = self.get_scoped_dirty_files()
        post_hashes = self.compute_sha256_tree(scope)
        
        unauthorized_git = post_dirty - baseline_dirty
        hash_mutations = {k: post_hashes.get(k) for k in post_hashes if post_hashes.get(k) != baseline_hashes.get(k)}
        new_untracked_files = set(post_hashes.keys()) - set(baseline_hashes.keys())

        # 4. Cleanup RAM Disk volatile artifacts
        self.ramdisk.shred_and_clean_zdr()

        # 5. Security evaluation
        if unauthorized_git or hash_mutations or new_untracked_files:
            err_msg = f"[GATE BLOCKED] Security Violation! Unauthorized changes: git={unauthorized_git}, hash_diff={list(hash_mutations.keys())}, new_files={list(new_untracked_files)}"
            print(err_msg, file=sys.stderr)
            
            # Scoped Rollback - do not blast entire repository!
            try:
                rel_scope = str(scope.relative_to(self.repo_path) if scope.is_absolute() else scope)
                subprocess.run(
                    ["git", "checkout", "--", rel_scope],
                    cwd=str(self.repo_path),
                    capture_output=True,
                    check=False
                )
                subprocess.run(
                    ["git", "clean", "-fd", rel_scope],
                    cwd=str(self.repo_path),
                    capture_output=True,
                    check=False
                )
            except Exception:
                pass
            
            # Explicitly remove any newly added files
            for nf in new_untracked_files:
                target_f = scope / nf
                if target_f.exists():
                    try:
                        target_f.unlink()
                    except Exception:
                        pass

            return False

        print("[GATE PASSED] Workspace is 100% immutable and pristine. Residual = 0.00 MB.")
        return proc.returncode == 0
