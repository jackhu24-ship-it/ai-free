"""PHANToM Grid :: Pawn-Sync Executor (Rule 252 / PITFALL-111)

The ONLY sanctioned path for returning worktree results to the mother repo.
Never copy a whole worktree folder over the mother repo.

Guarantees
----------
1. Whitelist-only: config/pawn_sync_whitelist.json declares allowed paths.
2. Timestamp gate: a source file older than (or equal to) its mother copy is skipped.
3. Atomic replace: write .pawn_tmp, fsync, os.replace (mother is never half-written).
4. handoff.md is never blind-copied: union-merged with full section preservation.

Usage
-----
  python scripts/execute_pawn_sync.py --worktree . --dry-run
  python scripts/execute_pawn_sync.py --worktree . --only scripts/
  python scripts/execute_pawn_sync.py --worktree . --mother "G:\\...\\260803_opencode"
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
import shutil
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
GUARD_PATH = REPO / "scripts" / "handoff_guard.py"
DEFAULT_CONFIG = REPO / "config" / "pawn_sync_whitelist.json"


def load_guard():
    spec = importlib.util.spec_from_file_location("handoff_guard", GUARD_PATH)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def load_config(path: Path) -> dict:
    if not path.exists():
        raise FileNotFoundError(f"whitelist config not found: {path}")
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def is_denied(rel: str, deny_dirs: set[str], deny_suffixes: set[str]) -> bool:
    parts = Path(rel).parts
    if any(part in deny_dirs for part in parts):
        return True
    return Path(rel).suffix.lower() in deny_suffixes


def iter_allowed(
    worktree: Path, allow: list[str], deny_dirs: set[str], deny_suffixes: set[str], only: str | None
):
    seen: set[str] = set()
    for entry in allow:
        target = worktree / entry
        if entry.endswith("/"):
            if not target.is_dir():
                continue
            for root, dirs, files in os.walk(target):
                dirs[:] = [d for d in dirs if d not in deny_dirs]
                for name in files:
                    src = Path(root) / name
                    rel = src.relative_to(worktree).as_posix()
                    if is_denied(rel, deny_dirs, deny_suffixes):
                        continue
                    if only and not (rel == only or rel.startswith(only)):
                        continue
                    if rel not in seen:
                        seen.add(rel)
                        yield src, rel
        elif target.is_file():
            rel = target.relative_to(worktree).as_posix()
            if is_denied(rel, deny_dirs, deny_suffixes):
                continue
            if only and not (rel == only or rel.startswith(only)):
                continue
            if rel not in seen:
                seen.add(rel)
                yield target, rel


def atomic_copy(src: Path, dst: Path) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    tmp = dst.with_name(dst.name + ".pawn_tmp")
    shutil.copy2(src, tmp)
    with open(tmp, "rb+") as fh:
        os.fsync(fh.fileno())
    os.replace(tmp, dst)


def sync_handoff(guard, worktree: Path, mother: Path, dry_run: bool) -> str:
    src, dst = worktree / "handoff.md", mother / "handoff.md"
    if not src.exists() or not dst.exists():
        return "skipped (missing handoff)"
    src_text, dst_text = guard.read_text(src), guard.read_text(dst)
    src_keys, dst_keys = set(guard.keyset(src_text)), set(guard.keyset(dst_text))
    if src_keys <= dst_keys:
        lost = sorted(dst_keys - src_keys)
        return f"skipped (worktree stale, mother holds {len(lost)} extra section(s))"
    try:
        merged = guard.merge_texts(dst_text, src_text)
    except ValueError as exc:
        return f"REFUSED ({exc})"
    if dry_run:
        return f"dry-run (would union-merge to {len(set(guard.keyset(merged)))} sections)"
    backups = guard.backup_dir()
    stamp = time.strftime("%Y%m%d_%H%M%S")
    shutil.copy2(dst, backups / f"handoff_pawnsync_{stamp}_G.md")
    if src.exists():
        shutil.copy2(src, backups / f"handoff_pawnsync_{stamp}_worktree.md")
    guard.write_text_atomic(dst, merged)
    return f"merged ({len(set(guard.keyset(merged)))} sections, sha256 {guard.sha16(dst)})"


def run(
    worktree: Path, mother: Path, config: dict, only: str | None, force: bool, dry_run: bool
) -> int:
    guard = load_guard()
    deny_dirs = set(config.get("deny_dirs", []))
    deny_suffixes = {s.lower() for s in config.get("deny_suffixes", [])}
    allow = config.get("allow", [])

    if worktree.resolve() == mother.resolve():
        print("[PAWN-SYNC][ABORT] worktree and mother repo are the same directory.")
        return 3
    if not mother.is_dir():
        print(f"[PAWN-SYNC][ABORT] mother repo not found: {mother}")
        return 3

    copied = skipped_older = unchanged = refused = 0
    actions: list[tuple[str, str, str]] = []

    for src, rel in iter_allowed(worktree, allow, deny_dirs, deny_suffixes, only):
        dst = mother / rel
        if rel == "handoff.md":
            result = sync_handoff(guard, worktree, mother, dry_run)
            actions.append(("handoff.md", "HANDOFF", result))
            if result.startswith("REFUSED"):
                refused += 1
            elif result.startswith(("merged", "dry-run")):
                copied += 1
            continue
        if not dst.exists():
            if not dry_run:
                atomic_copy(src, dst)
            actions.append((rel, "NEW", "copied" if not dry_run else "dry-run"))
            copied += 1
            continue
        src_time, dst_time = src.stat().st_mtime, dst.stat().st_mtime
        same_content = dst.stat().st_size == src.stat().st_size and guard.sha16(src) == guard.sha16(
            dst
        )
        if same_content:
            unchanged += 1
            continue
        if src_time <= dst_time + 1.0 and not force:
            skipped_older += 1
            actions.append((rel, "SKIP", "source not newer than mother"))
            continue
        if not dry_run:
            atomic_copy(src, dst)
        actions.append((rel, "UPDATE", "copied" if not dry_run else "dry-run"))
        copied += 1

    for rel, state, detail in actions:
        print(f"[PAWN-SYNC] {state:7} {rel} :: {detail}")

    print("=" * 78)
    print(
        f"[PAWN-SYNC] {'DRY-RUN' if dry_run else 'APPLIED'} "
        f"copied={copied} unchanged={unchanged} older_skipped={skipped_older} refused={refused}"
    )
    if not dry_run:
        parity = guard.ensure_parity(mother, None)
        print(f"[PAWN-SYNC] handoff parity (local SSOT): {parity}")
    print("=" * 78)
    return 2 if refused else 0


def default_mother() -> Path | None:
    env = os.environ.get("PHANTOM_MOTHER_REPO")
    if env:
        return Path(env)
    config = load_config(DEFAULT_CONFIG)
    configured = config.get("mother_repo")
    return Path(configured) if configured else None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Pawn-Sync executor (Rule 252)")
    parser.add_argument("--worktree", type=Path, default=Path.cwd())
    parser.add_argument("--mother", type=Path, default=None)
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    parser.add_argument(
        "--only", default=None, help="limit to one whitelisted relative path/prefix"
    )
    parser.add_argument("--force", action="store_true", help="copy even when source is not newer")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)

    try:
        config = load_config(args.config)
    except (FileNotFoundError, json.JSONDecodeError) as exc:
        print(f"[PAWN-SYNC][ABORT] {exc}")
        return 3
    mother = args.mother or default_mother()
    if mother is None:
        print("[PAWN-SYNC][ABORT] no mother repo configured (env PHANTOM_MOTHER_REPO).")
        return 3
    return run(
        args.worktree.resolve(), mother.resolve(), config, args.only, args.force, args.dry_run
    )


if __name__ == "__main__":
    sys.exit(main())
