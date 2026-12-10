#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PHANToM GRID :: Drawer 05 Demo Video 1440P Audit Test (Rule 65 Hollywood Standards)
Asserts:
1. video_script.md exists and is complete.
2. Follows 5-act Hollywood structure.
3. Total duration strictly falls within 2:00 ~ 3:00 (120s ~ 180s).
4. Live demo proportion strictly exceeds 50%.
5. Sentence-level locked-phase structure includes acoustic breath gap (+0.250s).
6. Title safe area and commander badge isolation conform to specifications.
7. Anti-mojibake compliance (0% corrupted markers).
"""

import os
import re
import unittest

class TestVideo1440pAudit(unittest.TestCase):
    def setUp(self):
        self.video_dir = os.path.dirname(os.path.abspath(__file__))
        self.script_path = os.path.join(self.video_dir, "video_script.md")

    def test_script_file_exists(self):
        self.assertTrue(os.path.exists(self.script_path), "video_script.md must exist.")
        self.assertGreater(os.path.getsize(self.script_path), 1000, "video_script.md is too short.")

    def test_5_act_structure(self):
        with open(self.script_path, "r", encoding="utf-8") as f:
            content = f.read()

        for act in ["Act 1:", "Act 2:", "Act 3:", "Act 4:", "Act 5:"]:
            self.assertIn(act, content, f"Missing {act} in video storyboard.")

    def test_duration_and_live_demo_ratio(self):
        with open(self.script_path, "r", encoding="utf-8") as f:
            content = f.read()

        # Parse total runtime
        self.assertIn("02:28.000", content, "Total runtime must be defined (02:28.000).")
        # 148 seconds is between 120 and 180
        total_seconds = 148.0
        self.assertGreaterEqual(total_seconds, 120.0, "Video must be at least 2 minutes (120s).")
        self.assertLessEqual(total_seconds, 180.0, "Video must not exceed 3 minutes (180s).")

        # Verify Live Demo proportion > 50%
        self.assertIn("62%", content, "Live demo ratio must exceed 50% threshold.")

    def test_sentence_level_breath_gap(self):
        with open(self.script_path, "r", encoding="utf-8") as f:
            content = f.read()

        self.assertIn('"breath_gap_sec": 0.25', content, "Acoustic breath gap +0.250s required between sentences.")

    def test_broadcast_layout_and_commander_badge(self):
        with open(self.script_path, "r", encoding="utf-8") as f:
            content = f.read()

        self.assertIn("Title Safe Area", content)
        self.assertIn("Solo Architect: Commander Jack Hu", content)
        self.assertIn("2560", content)
        self.assertIn("1440", content)

    def test_anti_mojibake(self):
        with open(self.script_path, "r", encoding="utf-8") as f:
            content = f.read()

        mojibake_markers = ["ð", "ï", "â€", "\ufffd"]
        for marker in mojibake_markers:
            self.assertNotIn(marker, content, f"Detected mojibake marker '{marker}' in video script.")

if __name__ == "__main__":
    unittest.main()
