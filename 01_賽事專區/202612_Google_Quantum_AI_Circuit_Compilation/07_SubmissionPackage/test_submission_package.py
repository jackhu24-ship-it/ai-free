# -*- coding: utf-8 -*-
"""
PHANToM GRID :: Drawer 07 Submission Package Audit Suite
Automates the 7 hard assertions required by Rule 65 & Rule 36.
"""
import os
import re
import unittest

class TestSubmissionPackage(unittest.TestCase):
    def setUp(self):
        self.sub_dir = os.path.dirname(os.path.abspath(__file__))
        self.package_path = os.path.join(self.sub_dir, "Official_Submission_Copy_Package.md")

    def test_file_exists(self):
        self.assertTrue(os.path.exists(self.package_path), "Official_Submission_Copy_Package.md missing")

    def test_assertion_1_clean_utf8_no_mojibake(self):
        with open(self.package_path, "r", encoding="utf-8") as f:
            content = f.read()
        for bad_char in ["\ufffd", "ð", "ï", "â€"]:
            self.assertNotIn(bad_char, content, f"Mojibake found: {bad_char}")

    def test_assertion_2_short_pitch_single_line_limit(self):
        with open(self.package_path, "r", encoding="utf-8") as f:
            content = f.read()
        pitch_match = re.search(r'\[Field 2\] Short Pitch\s*\n\[Plain Text / One-Line Copy\]\s*\n```text\s*\n(.*?)\n```', content, re.DOTALL)
        self.assertIsNotNone(pitch_match, "Short pitch block not found")
        short_pitch = pitch_match.group(1).strip()
        # Verify single line (no internal newlines)
        self.assertNotIn("\n", short_pitch, "Short pitch must be a single line")
        # Verify length <= 280 chars
        self.assertLessEqual(len(short_pitch), 280, f"Short pitch length {len(short_pitch)} exceeds 280 chars limit")

    def test_assertion_3_tags_hyphenated(self):
        with open(self.package_path, "r", encoding="utf-8") as f:
            content = f.read()
        tags_match = re.search(r'\[Field 3\] Competition Tags\s*\n\[Hyphenated Format\]\s*\n```text\s*\n(.*?)\n```', content, re.DOTALL)
        self.assertIsNotNone(tags_match, "Tags block not found")
        tags_raw = tags_match.group(1).strip()
        tags = [t.strip() for t in tags_raw.split(",")]
        for tag in tags:
            self.assertTrue(re.match(r'^[a-z0-9\-]+$', tag), f"Tag '{tag}' is not hyphenated format")

    def test_assertion_4_repro_command_with_b_main(self):
        with open(self.package_path, "r", encoding="utf-8") as f:
            content = f.read()
        repro_match = re.search(r'\[Field 6\] 3-Line Fast Reproduction Command\s*\n\s*```bash\s*\n(.*?)\n```', content, re.DOTALL)
        self.assertIsNotNone(repro_match, "Reproduction command block not found")
        cmd_text = repro_match.group(1).strip()
        self.assertIn("-b main", cmd_text, "Reproduction command must specify '-b main'")
        lines = [l for l in cmd_text.splitlines() if l.strip()]
        self.assertEqual(len(lines), 3, f"Reproduction commands must have exactly 3 lines, got {len(lines)}")

    def test_assertion_5_dual_timezone_schedule(self):
        with open(self.package_path, "r", encoding="utf-8") as f:
            content = f.read()
        self.assertIn("Dual-Timezone Milestone", content)
        self.assertIn("Pacific Time (PT", content)
        self.assertIn("Taiwan Standard (UTC+8)", content)

    def test_assertion_6_team_and_contact(self):
        with open(self.package_path, "r", encoding="utf-8") as f:
            content = f.read()
        self.assertIn("[Field 9] Team & Contact", content)
        self.assertIn("Solo Architect Commander Jack Hu", content)

    def test_assertion_7_dual_sign_off_seal(self):
        with open(self.package_path, "r", encoding="utf-8") as f:
            content = f.read()
        self.assertIn("[ RATIFIED & CO-SIGNED BY: 🎖️ SUPREME COMMANDER JACK HU ✕ 👩‍💼 COMMANDER XIAOMI ]", content)

if __name__ == "__main__":
    unittest.main()
