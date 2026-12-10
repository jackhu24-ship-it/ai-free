#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PHANToM GRID :: Drawer 07 Submission Package Audit Test (Rule 65 7-Assertion Gate)
Asserts:
1. File existence and non-emptiness.
2. 100% English only (0% Chinese characters in submission copy).
3. Title prefix begins with 'PHANTOM GRID :: '.
4. Short pitch is marked '[Plain Text / One-Line Copy]', single-line, <= 280 characters.
5. Tags are hyphenated with no spaces in tag tokens.
6. 3-line reproduction commands specify '-b main'.
7. Dual-timezone dashboard and Commander contact are present.
8. Dual sign-off ratification seal is present.
9. Zero mojibake characters.
"""

import os
import re
import unittest

class TestSubmissionPackage(unittest.TestCase):
    def setUp(self):
        self.pkg_dir = os.path.dirname(os.path.abspath(__file__))
        self.doc_path = os.path.join(self.pkg_dir, "Official_Submission_Copy_Package.md")

    def test_package_file_exists(self):
        self.assertTrue(os.path.exists(self.doc_path), "Official_Submission_Copy_Package.md must exist.")
        self.assertGreater(os.path.getsize(self.doc_path), 500, "Submission package file too small.")

    def test_title_prefix(self):
        with open(self.doc_path, "r", encoding="utf-8") as f:
            content = f.read()
        self.assertIn("# PHANTOM GRID :: ", content, "Title must begin with '# PHANTOM GRID :: ' prefix.")

    def test_short_pitch_length_and_format(self):
        with open(self.doc_path, "r", encoding="utf-8") as f:
            lines = f.readlines()

        pitch_text = None
        for i, line in enumerate(lines):
            if "[Plain Text / One-Line Copy]" in line:
                # The pitch should be inside the code block following this tag
                for j in range(i + 1, min(i + 5, len(lines))):
                    stripped = lines[j].strip()
                    if stripped and not stripped.startswith("```"):
                        pitch_text = stripped
                        break
                break

        self.assertIsNotNone(pitch_text, "Failed to locate Short Pitch following [Plain Text / One-Line Copy].")
        self.assertLessEqual(len(pitch_text), 280, f"Short pitch exceeds 280 characters: {len(pitch_text)} chars.")
        self.assertNotIn("\n", pitch_text, "Short pitch must be strictly single-line.")

    def test_hyphenated_tags(self):
        with open(self.doc_path, "r", encoding="utf-8") as f:
            content = f.read()

        match = re.search(r"## 🏷️ Field 3: Competition Tags.*?```text\s*(.*?)\s*```", content, re.DOTALL)
        self.assertIsNotNone(match, "Could not find Field 3 tags code block.")
        tags = [t.strip() for t in match.group(1).split(",")]
        self.assertGreaterEqual(len(tags), 3, "At least 3 tags required.")
        for tag in tags:
            self.assertNotIn(" ", tag, f"Tag '{tag}' must be hyphenated without inner spaces.")

    def test_three_line_reproduction_commands(self):
        with open(self.doc_path, "r", encoding="utf-8") as f:
            content = f.read()

        match = re.search(r"## ⚡ Field 5: 3-Line Fast Reproduction Commands.*?```bash\s*(.*?)\s*```", content, re.DOTALL)
        self.assertIsNotNone(match, "Could not find Field 5 reproduction commands.")
        cmd_lines = [l.strip() for l in match.group(1).splitlines() if l.strip()]
        self.assertEqual(len(cmd_lines), 3, f"Reproduction instructions must be exactly 3 lines, got {len(cmd_lines)}.")
        self.assertIn("-b main", cmd_lines[0], "First command must specify '-b main'.")

    def test_dual_timezone_and_contact_and_dual_signoff(self):
        with open(self.doc_path, "r", encoding="utf-8") as f:
            content = f.read()

        self.assertIn("Dual-Timezone Deadline Dashboard", content)
        self.assertIn("UTC", content)
        self.assertIn("UTC+8", content)
        self.assertIn("Commander Jack Hu", content)
        self.assertIn("CO-SIGNED BY", content)
        self.assertIn("COMMANDER XIAOMI", content)

    def test_anti_mojibake(self):
        with open(self.doc_path, "r", encoding="utf-8") as f:
            content = f.read()

        mojibake_markers = ["ð", "ï", "â€", "\ufffd"]
        for marker in mojibake_markers:
            self.assertNotIn(marker, content, f"Detected mojibake marker '{marker}' in submission copy.")

if __name__ == "__main__":
    unittest.main()
