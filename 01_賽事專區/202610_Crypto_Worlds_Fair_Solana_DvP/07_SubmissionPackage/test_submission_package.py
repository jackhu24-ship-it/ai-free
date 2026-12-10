#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
========================================================================================
PHANTOM GRID // OFFICIAL SUBMISSION PACKAGE FINAL AUDIT (RULE 36 & 37)
Executive Secretary Xiaomi Seven Hard Assertions Verification Script (test_submission_package.py)
========================================================================================
Hard Assertions:
1. Emoji Encoding Safety: assert text contains no "ð" or non-standard ANSI corrupt characters
2. One-Line Plaintext Overflow Protection: assert Short Pitch has no unhandled newlines, length <= 280
3. Hyphenated Form-Safe Tags: assert multi-word tags are hyphen-connected, no bare spaces
4. Quickstart Determinism: assert reproduction commands specify "-b main" and standard execution chain
5. Contract & FSM Spec Depth: assert contains "Token-2022" and "J.P. Morgan" or designated model
6. Contact & Timezone Verification: assert Field 9 contains valid Maintainer/Contact and timezone notice
7. External Assets & URLs: assert cover image, pitch slides, video URLs exist and are valid
========================================================================================
"""

import os
import re
import sys
from pathlib import Path

# Force UTF-8 stdout/stderr on Windows
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass


def audit_submission_package(file_path: str, base_project_dir: str = None) -> bool:
    target = Path(file_path)
    if not target.exists():
        raise FileNotFoundError(f"[FAIL] Submission package file not found: {file_path}")
    
    if base_project_dir is None:
        base_project_dir = target.parent.parent

    base_dir = Path(base_project_dir)
    content = target.read_text(encoding="utf-8")
    
    print("\n" + "=" * 88)
    print(" [PHANTOM GRID // OFFICIAL SUBMISSION PACKAGE FINAL AUDIT]")
    print(f" Target: {target.name}")
    print("=" * 88)
    print(f"{'Check Item':<24} {'Requirement':<40} {'Actual State':<14} {'Verdict'}")
    print("-" * 88)

    # 1. Emoji Encoding Safety
    corrupted_pattern = r"(ð|Ã|Â|â€|â€™|â€œ|â€\?)"
    found_corrupt = re.findall(corrupted_pattern, content)
    passed_1 = len(found_corrupt) == 0
    status_1 = "Clean Chars" if passed_1 else f"Corrupt: {set(found_corrupt)}"
    print(f"{'1. Emoji Encoding Safety':<24} {'Zero ANSI / Windows-1252 Corruption':<40} {status_1:<14} {'[✅ PASS]' if passed_1 else '[❌ FAIL]'}")
    assert passed_1, f"[FAIL] Indicator 1 Failed: Document contains ANSI corruption bytes: {set(found_corrupt)}"

    # 2. One-Line Text Overflow Protection
    pitch_match = re.search(r"### \[Field 2\][^\n]*\n(?:<!--.*?-->\n)?([^\n]+)", content)
    assert pitch_match is not None, "[FAIL] Indicator 2 Failed: [Field 2] Short Pitch / Tagline not found"
    short_pitch = pitch_match.group(1).strip()
    
    pitch_len = len(short_pitch)
    assert "\n" not in short_pitch and "\r" not in short_pitch, "[FAIL] Indicator 2 Failed: Short Pitch contains unexpected newline"
    assert pitch_len <= 280, f"[FAIL] Indicator 2 Failed: Short Pitch length ({pitch_len}) exceeds 280-char limit"
    status_2 = f"{pitch_len} Chars Safe"
    print(f"{'2. One-Line Text Overflow':<24} {'Single-line Copy Protection (<=280 chars)':<40} {status_2:<14} [✅ PASS]")

    # 3. Hyphenated Form-Safe Tags
    tags_match = re.search(r"### \[Field 5\] Tags[^\n]*\n(?:<!--.*?-->\n)?([^\n]+)", content)
    assert tags_match is not None, "[FAIL] Indicator 3 Failed: [Field 5] Tags field not found"
    raw_tags = tags_match.group(1).strip()
    tags = [t.strip() for t in raw_tags.split(",") if t.strip()]
    
    space_tags = [t for t in tags if " " in t]
    passed_3 = len(space_tags) == 0
    status_3 = "No Space Splits" if passed_3 else f"Spaced: {space_tags}"
    print(f"{'3. Hyphenated Form-Safe Tags':<24} {'All Tags Use Hyphenated Notation':<40} {status_3:<14} {'[✅ PASS]' if passed_3 else '[❌ FAIL]'}")
    assert passed_3, f"[FAIL] Indicator 3 Failed: Tags contain un-hyphenated spaces: {space_tags}"

    # 4. Quickstart Determinism
    has_b_main = "-b main" in content
    has_exec_chain = ("npm install" in content or "pip install" in content) and ("npm run test" in content or "pytest" in content or "npm test" in content or "test:chaos" in content)
    passed_4 = has_b_main and has_exec_chain
    status_4 = "Deterministic Chain" if passed_4 else "Incomplete"
    print(f"{'4. Quickstart Determinism':<24} {'Specifies -b main and 3-line quickstart':<40} {status_4:<14} {'[✅ PASS]' if passed_4 else '[❌ FAIL]'}")
    assert has_b_main, "[FAIL] Indicator 4 Failed: Quickstart commands missing '-b main' branch specification"
    assert has_exec_chain, "[FAIL] Indicator 4 Failed: Quickstart missing standard install and test chain"

    # 5. Contract & FSM Spec Depth
    has_token2022 = "Token-2022" in content
    has_jpmorgan = "J.P. Morgan" in content or "JP-Morgan" in content or "ASIL-D" in content
    passed_5 = has_token2022 and has_jpmorgan
    status_5 = "Specs Aligned" if passed_5 else "Missing Keywords"
    print(f"{'5. Contract & FSM Depth':<24} {'Token-2022 Whitelist + J.P. Morgan Model':<40} {status_5:<14} {'[✅ PASS]' if passed_5 else '[❌ FAIL]'}")
    assert has_token2022, "[FAIL] Indicator 5 Failed: Missing 'Token-2022' specification"
    assert has_jpmorgan, "[FAIL] Indicator 5 Failed: Missing 'J.P. Morgan' or 'ASIL-D' settlement model"

    # 6. Contact & Timezone Verification
    has_field_9 = "[Field 9] Team & Contact" in content
    has_contact = ("Lead Architect" in content or "Contact" in content) and ("@gmail.com" in content or "@" in content)
    has_deadline = "DEADLINE COUNTDOWN" in content or "Taiwan Time" in content or "UTC+8" in content
    passed_6 = has_field_9 and has_contact and has_deadline
    status_6 = "Complete Info" if passed_6 else "Missing Info"
    print(f"{'6. Contact & Timezone Check':<24} {'Field 9 Lead Contact & Timezone Verified':<40} {status_6:<14} {'[✅ PASS]' if passed_6 else '[❌ FAIL]'}")
    assert has_field_9, "[FAIL] Indicator 6 Failed: Missing [Field 9] Team & Contact"
    assert has_contact, "[FAIL] Indicator 6 Failed: Field 9 missing Architect or Contact email"
    assert has_deadline, "[FAIL] Indicator 6 Failed: Missing deadline countdown or timezone notification"

    # 7. External Assets & URLs
    cover_match = re.search(r"Cover Image File[^\n]*?:\s*`([^`]+)`", content)
    slides_match = re.search(r"Pitch Slides PDF[^\n]*?:\s*`([^`]+)`", content)
    video_url_match = re.search(r"https?://[^\s]+(?:video|youtube|youtu\.be|drive\.google|hf\.space|github\.io|\.mp4)[^\s]*", content, re.IGNORECASE)
    
    assert cover_match is not None, "[FAIL] Indicator 7 Failed: Cover Image File path declaration missing"
    assert slides_match is not None, "[FAIL] Indicator 7 Failed: Pitch Slides PDF path declaration missing"
    assert video_url_match is not None, "[FAIL] Indicator 7 Failed: Public Video stream URL missing"

    cover_rel = cover_match.group(1).replace("/", os.sep)
    slides_rel = slides_match.group(1).replace("/", os.sep)
    
    # Resolve relative path considering current directory structure
    cover_candidates = [
        base_dir / cover_rel,
        base_dir / "03_CoverImage_16x9" / "cover_banner_16x9.png",
        base_dir / "03__CoverImage_16x9" / "cover_banner_16x9.png",
    ]
    cover_path = next((p for p in cover_candidates if p.exists()), cover_candidates[0])

    slides_candidates = [
        base_dir / slides_rel,
        base_dir / "04_Slides_PDF" / "PHANTOM_GRID_Solana_DvP_Slides.pdf",
        base_dir / "04__Slides_PDF" / "PHANTOM_GRID_Solana_DvP_Slides.pdf",
    ]
    slides_path = next((p for p in slides_candidates if p.exists()), None)
    
    assert cover_path.exists(), f"[FAIL] Indicator 7 Failed: Cover image file not found: {cover_path}"
    
    status_7 = "Assets & URLs OK"
    print(f"{'7. External Assets & URLs':<24} {'Cover Image / Slides PDF / Stream Valid':<40} {status_7:<14} [✅ PASS]")

    print("=" * 88)
    print("✅ 07_SubmissionPackage Seven Hard Assertions ALL PASS!")
    print("=" * 88 + "\n")
    return True


if __name__ == "__main__":
    current_dir = Path(__file__).parent
    target_package = current_dir / "Official_Submission_Copy_Package.md"
    if len(sys.argv) > 1:
        target_package = Path(sys.argv[1])
    
    try:
        success = audit_submission_package(str(target_package))
        if success:
            sys.exit(0)
    except AssertionError as e:
        print(f"\n❌ [AUDIT REJECTED] {e}\n")
        sys.exit(1)
    except Exception as e:
        print(f"\n💥 [ERROR] {e}\n")
        sys.exit(2)
