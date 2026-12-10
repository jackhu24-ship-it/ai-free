# -*- coding: utf-8 -*-
"""
PHANToM GRID :: Drawer 05 Video 1440P Audit Suite
Validates screenplay compliance against Rule 65 Hollywood Cinema & Rule 59 Phase-Locking standards.
"""
import os
import re
import unittest

class TestVideo1440pAudit(unittest.TestCase):
    def setUp(self):
        self.video_dir = os.path.dirname(os.path.abspath(__file__))
        self.script_path = os.path.join(self.video_dir, "video_script.md")

    def test_script_exists(self):
        self.assertTrue(os.path.exists(self.script_path), "video_script.md does not exist")

    def test_5_act_structure(self):
        with open(self.script_path, "r", encoding="utf-8") as f:
            content = f.read()
        for act_num in range(1, 6):
            self.assertIn(f"Act {act_num}:", content, f"Missing Act {act_num} in video script")

    def test_total_duration_and_live_demo_ratio(self):
        with open(self.script_path, "r", encoding="utf-8") as f:
            content = f.read()

        # Check total duration (e.g. 150.00s / 02:30)
        dur_match = re.search(r'Total Target Duration\*\*:\s*(\d{2}):(\d{2})', content)
        self.assertIsNotNone(dur_match, "Total target duration header missing")
        mins = int(dur_match.group(1))
        secs = int(dur_match.group(2))
        total_seconds = mins * 60 + secs
        self.assertGreaterEqual(total_seconds, 120, "Video duration is less than 2:00 (120s)")
        self.assertLessEqual(total_seconds, 180, "Video duration exceeds 3:00 (180s)")

        # Golden window check: 2:15 (135s) to 2:45 (165s)
        self.assertTrue(135 <= total_seconds <= 165, f"Duration {total_seconds}s not in golden window 135s-165s")

        # Live Demo ratio > 50%
        ratio_match = re.search(r'Live Demo Ratio\*\*:\s*([\d\.]+)%', content)
        self.assertIsNotNone(ratio_match, "Live demo ratio header missing")
        ratio = float(ratio_match.group(1))
        self.assertGreater(ratio, 50.0, f"Live demo ratio {ratio}% must be strictly > 50.0%")

    def test_rule_59_phase_locking(self):
        with open(self.script_path, "r", encoding="utf-8") as f:
            content = f.read()
        self.assertIn("0.250s breath gap", content, "Rule 59 0.250s breath gap missing")
        self.assertIn("Subtitle (42pt Single-Line)", content, "42pt single-line subtitle required")

    def test_studio_layout_telemetry(self):
        with open(self.script_path, "r", encoding="utf-8") as f:
            content = f.read()
        self.assertIn("2560 x 1440", content)
        self.assertIn("[40, 135, 1270, 825]", content)
        self.assertIn("30pt Bold Cyan", content)
        self.assertIn("en-US-ChristopherNeural", content)
        self.assertIn("Solo Architect: Commander Jack Hu", content)

    def test_anti_mojibake(self):
        with open(self.script_path, "r", encoding="utf-8") as f:
            content = f.read()
        for bad_char in ["\ufffd", "ð", "ï", "â€"]:
            self.assertNotIn(bad_char, content, f"Mojibake character found: {bad_char}")

if __name__ == "__main__":
    unittest.main()
