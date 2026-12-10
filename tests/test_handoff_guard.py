"""Unit tests for the PITFALL-111 handoff integrity guard."""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "handoff_guard", ROOT / "scripts" / "handoff_guard.py"
)
assert SPEC is not None and SPEC.loader is not None
hg = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = hg
SPEC.loader.exec_module(hg)

HEADER = (
    "# PHANToM Grid :: Handoff\n"
    "> **交接簽章版本**： {stamp}-COMMANDER-TEST\n\n---\n\n"
    "## 一、當前作戰核心進度 (Ground Truth State)\n\n"
)
FOOTER = "\n## 二、統帥裁定掛起備忘儲備庫\n- ledger body\n"


@pytest.fixture(autouse=True)
def _isolate_backups(tmp_path, monkeypatch):
    ssot = tmp_path / "ssot"
    ssot.mkdir(exist_ok=True)
    monkeypatch.setenv("PHANTOM_LOCAL_SSOT", str(ssot))


def build(stamp: str, sections: list[tuple[str, str, str]]) -> str:
    body = "".join(f"### [{key}] {title}\n{text}\n\n" for key, title, text in sections)
    return HEADER.format(stamp=stamp) + body + FOOTER.lstrip("\n")


def write(path: Path, text: str) -> Path:
    path.write_text(text, encoding="utf-8", newline="")
    return path


def test_check_detects_split_brain(tmp_path):
    mother = write(
        tmp_path / "mother.md", build("2026.11.26-0200", [("AAA-2026-11-26-0100", "A", "a")])
    )
    local = write(
        tmp_path / "local.md", build("2026.11.25-2200", [("BBB-2026-11-25-2000", "B", "b")])
    )
    report = hg.compare(mother, local)
    assert report["split"] is True
    assert report["only_left"] == ["AAA-2026-11-26-0100@20261126T010000"]
    assert report["only_right"] == ["BBB-2026-11-25-2000@20261125T200000"]
    assert hg.cmd_check(mother, local) == 2


def test_check_passes_when_in_sync(tmp_path):
    text = build("2026.11.26-0200", [("AAA-2026-11-26-0100", "A", "a")])
    mother = write(tmp_path / "mother.md", text)
    local = write(tmp_path / "local.md", text)
    assert hg.cmd_check(mother, local) == 0


def test_merge_preserves_all_sections_and_order(tmp_path):
    mother = write(
        tmp_path / "mother.md",
        build(
            "2026.11.26-0200",
            [
                ("AAA-2026-11-26-0100", "A", "newest"),
                ("BBB-2026-11-25-2300", "B", "older"),
            ],
        ),
    )
    local = write(
        tmp_path / "local.md",
        build(
            "2026.11.25-2200",
            [
                ("CCC-2026-11-25-2350", "C", "middle"),
                ("BBB-2026-11-25-2300", "B", "older"),
            ],
        ),
    )
    assert hg.cmd_merge(mother, local) == 0
    merged = hg.read_text(mother)
    assert hg.read_text(local) == merged
    for key in ("AAA-2026-11-26-0100", "BBB-2026-11-25-2300", "CCC-2026-11-25-2350"):
        assert key in merged
    assert merged.index("CCC-2026-11-25-2350") < merged.index("BBB-2026-11-25-2300")


def test_merge_refuses_conflicting_shared_block(tmp_path):
    mother = write(
        tmp_path / "mother.md",
        build("2026.11.26-0200", [("AAA-2026-11-26-0100", "A", "mother version")]),
    )
    local = write(
        tmp_path / "local.md",
        build("2026.11.25-2200", [("AAA-2026-11-26-0100", "A", "local version")]),
    )
    assert hg.cmd_merge(mother, local) == 3
    assert "mother version" in hg.read_text(mother)


def test_copy_refuses_to_erase_sections(tmp_path):
    dst = write(
        tmp_path / "mother.md",
        build(
            "2026.11.26-0200",
            [("AAA-2026-11-26-0100", "A", "a"), ("BBB-2026-11-25-2300", "B", "b")],
        ),
    )
    src = write(
        tmp_path / "stale.md", build("2026.11.25-2100", [("AAA-2026-11-26-0100", "A", "a")])
    )
    before = hg.read_text(dst)
    assert hg.cmd_copy(src, dst, force=False) == 2
    assert hg.read_text(dst) == before
    assert hg.cmd_copy(src, dst, force=True) == 0
    assert "BBB-2026-11-25-2300" not in hg.read_text(dst)


def test_crossing_receipts_append_at_tail(tmp_path):
    mother = write(
        tmp_path / "mother.md",
        build("2026.11.26-0200", [("AAA-2026-11-26-0100", "A", "a")]),
    )
    receipt = "### [SOVEREIGN-CROSSING] 2026-11-26 02:00:00 CST :: SEALED\n- worm\n\n"
    local = write(
        tmp_path / "local.md",
        build("2026.11.25-2200", [("AAA-2026-11-26-0100", "A", "a")]) + receipt,
    )
    assert hg.cmd_merge(mother, local) == 0
    merged = hg.read_text(mother)
    assert merged.rstrip().endswith("- worm")
    assert merged.index("## 二、") < merged.index("SOVEREIGN-CROSSING")


def test_duplicate_crossing_tags_are_not_collapsed(tmp_path):
    mother = write(
        tmp_path / "mother.md",
        build("2026.11.26-0200", [("AAA-2026-11-26-0100", "A", "a")]),
    )
    receipts = (
        "### [SOVEREIGN-CROSSING] 2026-11-25 09:24:56 CST :: SEALED\n- one\n\n"
        "### [SOVEREIGN-CROSSING] 2026-11-25 12:48:08 CST :: SEALED\n- two\n\n"
        "### [SOVEREIGN-CROSSING] 2026-11-25 22:25:19 CST :: SEALED\n- three\n\n"
    )
    local = write(
        tmp_path / "local.md",
        build("2026.11.25-2200", [("AAA-2026-11-26-0100", "A", "a")]) + receipts,
    )
    uids = hg.keyset(hg.read_text(local))
    assert len({uid for uid in uids if uid.startswith("SOVEREIGN-CROSSING")}) == 3
    assert hg.cmd_merge(mother, local) == 0
    merged = hg.read_text(mother)
    for marker in ("- one", "- two", "- three"):
        assert marker in merged
    assert merged.index("- one") < merged.index("- two") < merged.index("- three")


def test_constitution_guard_detects_missing_marker(tmp_path):
    repo = tmp_path
    (repo / "config").mkdir()
    (repo / "config" / "constitution_guard.json").write_text(
        json.dumps({"required_markers": ["Rule 252", "PITFALL-111"]}),
        encoding="utf-8",
    )
    agents = repo / "AGENTS.md"
    agents.write_text("Rule 252 kept\nPITFALL-111 kept\n", encoding="utf-8")
    assert hg.cmd_check_constitution(repo) == 0

    agents.write_text("Rule 252 kept\n", encoding="utf-8")
    assert hg.cmd_check_constitution(repo) == 2

    agents.unlink()
    assert hg.cmd_check_constitution(repo) == 3
