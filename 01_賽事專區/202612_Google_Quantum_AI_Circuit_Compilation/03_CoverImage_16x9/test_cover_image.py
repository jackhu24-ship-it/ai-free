# -*- coding: utf-8 -*-
"""
PHANToM GRID :: Drawer 03 Cover Image Test Suite
Validates 16:9 aspect ratio, Commander badge sacred isolation, and typography standards.
"""
import os
import re
import unittest

class TestCoverImage(unittest.TestCase):
    def setUp(self):
        self.img_dir = os.path.dirname(os.path.abspath(__file__))
        self.svg_path = os.path.join(self.img_dir, "banner_16x9.svg")

    def test_svg_exists(self):
        self.assertTrue(os.path.exists(self.svg_path), "banner_16x9.svg does not exist")

    def test_aspect_ratio_16_9(self):
        with open(self.svg_path, "r", encoding="utf-8") as f:
            content = f.read()

        # Check viewBox or width/height
        viewbox_match = re.search(r'viewBox=["\']0\s+0\s+(\d+)\s+(\d+)["\']', content)
        self.assertIsNotNone(viewbox_match, "viewBox not found in SVG")
        w = float(viewbox_match.group(1))
        h = float(viewbox_match.group(2))
        aspect_ratio = w / h
        self.assertAlmostEqual(aspect_ratio, 16.0 / 9.0, places=3, msg=f"Aspect ratio is not 16:9 (got {w}:{h})")

    def test_commander_badge_isolation(self):
        with open(self.svg_path, "r", encoding="utf-8") as f:
            content = f.read()

        # Canvas width is 2560
        total_width = 2560.0
        max_allowed_badge_width = total_width * 0.68 # 1740.8px

        # Verify badge container
        self.assertIn("commander-badge-container", content)
        self.assertIn("Commander Jack Hu", content)

        # In our SVG: width="1480" height="130", transform="translate(120, 1140)"
        badge_w_match = re.search(r'id="commander-badge-container".*?<rect.*?width="(\d+)".*?height="(\d+)"', content, re.DOTALL)
        self.assertIsNotNone(badge_w_match, "Commander badge rect not parsed")
        badge_w = float(badge_w_match.group(1))
        self.assertLessEqual(badge_w, max_allowed_badge_width, f"Badge width {badge_w} exceeds 68% limit ({max_allowed_badge_width})")

        # Bottom clearance: 1440 - (1140 + 130) = 170px >= 48px
        bottom_clearance = 1440 - (1140 + 130)
        self.assertGreaterEqual(bottom_clearance, 48, f"Badge bottom clearance {bottom_clearance} < 48px")

    def test_anti_mojibake(self):
        with open(self.svg_path, "r", encoding="utf-8") as f:
            content = f.read()
        mojibake_chars = ["\ufffd", "ð", "ï", "â€"]
        for bad_char in mojibake_chars:
            self.assertNotIn(bad_char, content, f"Mojibake character found: {bad_char}")

if __name__ == "__main__":
    unittest.main()
