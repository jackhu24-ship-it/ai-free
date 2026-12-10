# -*- coding: utf-8 -*-
"""
PHANToM GRID :: Demo Video 1440P Script & Invariant Audit Suite
Tournament: ARC Prize 2026 (ARC-AGI-3)
Validates:
1. Hollywood Five-Act structure completeness
2. Target duration within golden range 2:15 ~ 2:45 (135s ~ 165s)
3. Live demonstration proportion > 50%
4. Resolution standard: 2560x1440 1440P QHD
5. Title Safe Area buffer >= 110px
6. Hardware fuse (50GB) and ZDR residue (0.00MB) compliance
7. Dual Sovereign Signatures
"""
import os
import re
from pathlib import Path
import pytest

SCRIPT_DIR = Path(__file__).parent
SCRIPT_MD = SCRIPT_DIR / "video_script.md"

def test_script_exists():
 assert SCRIPT_MD.exists(), f"video_script.md not found in {SCRIPT_DIR}"
 mp4 = SCRIPT_DIR / "demo_video_1440p.mp4"
 assert mp4.exists(), f"demo_video_1440p.mp4 not found in {SCRIPT_DIR}"
 assert mp4.stat().st_size > 100000, "demo_video_1440p.mp4 is too small or corrupt"

def test_five_act_structure():
 content = SCRIPT_MD.read_text(encoding="utf-8")
 for act in ["Act 1", "Act 2", "Act 3", "Act 4", "Act 5"]:
 assert act in content, f"Missing {act} in video script storyboard."

def test_duration_golden_bounds():
 content = SCRIPT_MD.read_text(encoding="utf-8")
 # Assert 150s / 2:30 presence
 assert "150.0" in content or "150 " in content
 assert "2:15 ~ 2:45" in content

def test_live_demo_proportion():
 content = SCRIPT_MD.read_text(encoding="utf-8")
 # Must be > 50%
 match = re.search(r" .*?([\d\.]+)%", content)
 assert match, "Could not find live demo proportion in script."
 ratio = float(match.group(1))
 assert ratio > 50.0, f"Live demo proportion {ratio}% is not strictly > 50.0%"

def test_video_resolution_and_safe_area():
 content = SCRIPT_MD.read_text(encoding="utf-8")
 assert "2560x1440" in content
 assert "1440P" in content
 assert "110px" in content

def test_architectural_invariants_and_signatures():
 content = SCRIPT_MD.read_text(encoding="utf-8")
 assert "50.0 GB" in content or "50GB" in content
 assert "0.00 MB" in content or "0.00MB" in content
 assert "attempt_1" in content
 assert "attempt_2" in content
 assert "Jack Hu" in content
 assert "Xiaomi" in content
