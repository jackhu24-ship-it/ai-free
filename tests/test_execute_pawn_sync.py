"""Unit tests for the Rule 252 pawn-sync executor."""

from __future__ import annotations

import importlib.util
import os
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


hg = load_module("handoff_guard", ROOT / "scripts" / "handoff_guard.py")
pawn = load_module("execute_pawn_sync", ROOT / "scripts" / "execute_pawn_sync.py")

HEADER = (
    "# PHANToM Grid :: Handoff\n"
    "> **交接簽章版本**： {stamp}-COMMANDER-TEST\n\n---\n\n"
    "## 一、當前作戰核心進度 (Ground Truth State)\n\n"
)


def build(stamp: str, sections: list[tuple[str, str]]) -> str:
    body = "".join(f"### [{key}] {key}\nbody\n\n" for key, _ in sections)
    return HEADER.format(stamp=stamp) + body + "## 二、統帥裁定\n- ledger\n"


CONFIG = {
    "allow": ["scripts/", "handoff.md", "AGENTS.md"],
    "deny_dirs": ["__pycache__", ".git"],
    "deny_suffixes": [".tmp", ".pyc", ".log"],
}


@pytest.fixture(autouse=True)
def _isolate_ssot(tmp_path, monkeypatch):
    ssot = tmp_path / "ssot"
    ssot.mkdir(exist_ok=True)
    monkeypatch.setenv("PHANTOM_LOCAL_SSOT", str(ssot))


def touch(path: Path, text: str, mtime: float) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    os.utime(path, (mtime, mtime))
    return path


def test_whitelisted_newer_file_is_copied(tmp_path):
    worktree, mother = tmp_path / "wt", tmp_path / "mother"
    mother.mkdir()
    src = touch(worktree / "scripts" / "tool.py", "print('v2')\n", 2_000_000_000)
    assert pawn.run(worktree, mother, CONFIG, None, False, False) == 0
    assert (mother / "scripts" / "tool.py").read_text(encoding="utf-8") == src.read_text(
        encoding="utf-8"
    )
    assert not (mother / "scripts" / "tool.py.pawn_tmp").exists()


def test_older_source_is_skipped(tmp_path):
    worktree, mother = tmp_path / "wt", tmp_path / "mother"
    touch(mother / "scripts" / "tool.py", "mother\n", 2_000_000_500)
    touch(worktree / "scripts" / "tool.py", "stale\n", 2_000_000_000)
    assert pawn.run(worktree, mother, CONFIG, None, False, False) == 0
    assert (mother / "scripts" / "tool.py").read_text(encoding="utf-8") == "mother\n"


def test_denied_and_unlisted_files_are_ignored(tmp_path):
    worktree, mother = tmp_path / "wt", tmp_path / "mother"
    mother.mkdir()
    touch(worktree / "scripts" / "drop.tmp", "x", 2_000_000_000)
    touch(worktree / "other" / "secret.py", "x", 2_000_000_000)
    assert pawn.run(worktree, mother, CONFIG, None, False, False) == 0
    assert not (mother / "scripts" / "drop.tmp").exists()
    assert not (mother / "other" / "secret.py").exists()


def test_stale_worktree_handoff_cannot_erase_mother(tmp_path):
    worktree, mother = tmp_path / "wt", tmp_path / "mother"
    touch(
        mother / "handoff.md",
        build("2026.11.26-0200", [("AAA-2026-11-26-0100", "A"), ("BBB-2026-11-25-2300", "B")]),
        2_000_000_500,
    )
    touch(
        worktree / "handoff.md",
        build("2026.11.25-2100", [("AAA-2026-11-26-0100", "A")]),
        2_000_000_000,
    )
    assert pawn.run(worktree, mother, CONFIG, None, False, False) == 0
    mother_text = (mother / "handoff.md").read_text(encoding="utf-8")
    assert "BBB-2026-11-25-2300" in mother_text


def test_worktree_handoff_is_union_merged(tmp_path):
    worktree, mother = tmp_path / "wt", tmp_path / "mother"
    touch(
        mother / "handoff.md",
        build("2026.11.26-0200", [("AAA-2026-11-26-0100", "A"), ("BBB-2026-11-25-2300", "B")]),
        2_000_000_000,
    )
    touch(
        worktree / "handoff.md",
        build("2026.11.26-0300", [("CCC-2026-11-26-0200", "C"), ("AAA-2026-11-26-0100", "A")]),
        2_000_000_500,
    )
    assert pawn.run(worktree, mother, CONFIG, None, False, False) == 0
    mother_text = (mother / "handoff.md").read_text(encoding="utf-8")
    for key in ("AAA-2026-11-26-0100", "BBB-2026-11-25-2300", "CCC-2026-11-26-0200"):
        assert key in mother_text
