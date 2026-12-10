# -*- coding: utf-8 -*-
"""
PHANToM GRID :: Official Submission Package Audit Suite (test_submission_package.py)
Tournament: ARC Prize 2026 (ARC-AGI-3)
Implements Rule 36/37 and Rule 65 Seven Hard Assertions.
"""
import os
import re
from pathlib import Path
import pytest

PACKAGE_DIR = Path(__file__).parent
TARGET_FILE = PACKAGE_DIR / "Official_Submission_Copy_Package.md"

def test_package_file_exists():
    assert TARGET_FILE.exists(), f"Submission package markdown not found: {TARGET_FILE}"

def test_encoding_cleanliness():
    content = TARGET_FILE.read_text(encoding="utf-8")
    corrupt_pattern = re.compile(r"[\ufffd\uFFFD]")
    assert not corrupt_pattern.search(content), "Corrupted characters found in submission package!"

def test_short_pitch_single_line_limit():
    content = TARGET_FILE.read_text(encoding="utf-8")
    pitch_match = re.search(r"### \[Field 2\][^\n]*\n(?:<!--.*?-->\n)?([^\n]+)", content)
    assert pitch_match is not None, "[Field 2] Short Pitch / Tagline not found."
    short_pitch = pitch_match.group(1).strip()
    assert "\n" not in short_pitch and "\r" not in short_pitch, "Short pitch must be strictly on a single line."
    assert len(short_pitch) <= 280, f"Short pitch length ({len(short_pitch)}) exceeds 280-char limit!"

def test_hyphenated_tags():
    content = TARGET_FILE.read_text(encoding="utf-8")
    tags_match = re.search(r"### \[Field 5\] Tags[^\n]*\n(?:<!--.*?-->\n)?`?([^`\n]+)`?", content)
    assert tags_match is not None, "[Field 5] Tags field not found."
    raw_tags = tags_match.group(1).strip()
    tags = [t.strip() for t in raw_tags.split(",") if t.strip()]
    for t in tags:
        assert " " not in t, f"Tag '{t}' contains un-hyphenated space!"

def test_quickstart_determinism():
    content = TARGET_FILE.read_text(encoding="utf-8")
    assert "-b main" in content, "Quickstart commands missing '-b main' branch specification."
    assert "pip install" in content, "Quickstart missing dependency install command."
    assert "python runner.py" in content, "Quickstart missing runner execution."

def test_contract_and_fsm_depth():
    content = TARGET_FILE.read_text(encoding="utf-8")
    assert "ASIL-D" in content
    assert "50.0 GB" in content or "50GB" in content
    assert "0.00 MB" in content or "0.00MB" in content
    assert "ARC-AGI-3" in content

def test_contact_and_timezone_info():
    content = TARGET_FILE.read_text(encoding="utf-8")
    assert "[Field 9] Team & Contact" in content
    assert "Jack Hu" in content
    assert "Xiaomi" in content
    assert "@gmail.com" in content or "@" in content
    assert "DEADLINE COUNTDOWN" in content or "UTC" in content

def test_external_assets_declarations():
    content = TARGET_FILE.read_text(encoding="utf-8")
    base_proj = PACKAGE_DIR.parent
    
    cover_match = re.search(r"Cover Image File[^\n]*?:\s*`([^`]+)`", content)
    slides_match = re.search(r"Pitch Slides PDF[^\n]*?:\s*`([^`]+)`", content)
    video_match = re.search(r"Video Stream URL[^\n]*?:\s*`?([^\s`]+)`?", content)
    
    assert cover_match, "Missing Cover Image File declaration."
    assert slides_match, "Missing Pitch Slides PDF declaration."
    assert video_match, "Missing Video Stream URL declaration."
    
    cover_path = base_proj / cover_match.group(1).replace("/", os.sep)
    slides_path = base_proj / slides_match.group(1).replace("/", os.sep)
    
    assert cover_path.exists(), f"Cover image file does not exist: {cover_path}"
    assert slides_path.exists(), f"Slides file does not exist: {slides_path}"
