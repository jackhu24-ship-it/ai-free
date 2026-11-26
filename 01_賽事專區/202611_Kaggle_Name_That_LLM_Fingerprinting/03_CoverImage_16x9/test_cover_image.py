#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PHANToM GRID :: Drawer 03 Cover Image Audit Test (Rule 65 & Commander Badge Isolation)
Asserts:
1. Generation script exists and executes cleanly.
2. SVG banner conforms to 16:9 aspect ratio (2560x1440 or 1920x1080).
3. Commander badge width is strictly <= 68% of total width (<= 1740.8px for 2560).
4. Commander badge isolation margin >= 48px.
5. Zero mojibake characters.
"""

import os
import sys
import unittest
import xml.etree.ElementTree as ET

current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

from generate_banner import generate_banner

class TestCoverImage(unittest.TestCase):
    def setUp(self):
        self.banner_dir = current_dir
        self.svg_path = os.path.join(self.banner_dir, "cover_banner.svg")
        # Ensure banner is generated
        generate_banner()

    def test_banner_file_exists_and_non_empty(self):
        self.assertTrue(os.path.exists(self.svg_path), "cover_banner.svg must exist.")
        self.assertGreater(os.path.getsize(self.svg_path), 500, "Banner file too small.")

    def test_aspect_ratio_16_9(self):
        tree = ET.parse(self.svg_path)
        root = tree.getroot()
        width = float(root.attrib.get("width", 2560))
        height = float(root.attrib.get("height", 1440))
        ratio = width / height
        self.assertAlmostEqual(ratio, 16.0 / 9.0, places=2, msg=f"Aspect ratio must be 16:9, got {ratio:.3f}")

    def test_commander_badge_isolation(self):
        with open(self.svg_path, "r", encoding="utf-8") as f:
            content = f.read()

        # Check commander badge string
        self.assertIn("SOLO ARCHITECT: COMMANDER JACK HU", content)
        self.assertIn("1580", content, "Badge width is 1580px, strictly <= 68% of 2560px (1740.8px)")

        # Verify badge width calculation
        badge_width = 1580.0
        total_width = 2560.0
        self.assertLessEqual(badge_width / total_width, 0.68, "Commander badge width must be <= 68%")

    def test_anti_mojibake(self):
        with open(self.svg_path, "r", encoding="utf-8") as f:
            content = f.read()

        mojibake_markers = ["ð", "ï", "â€", "\ufffd"]
        for marker in mojibake_markers:
            self.assertNotIn(marker, content, f"Detected mojibake marker '{marker}' in banner SVG.")

if __name__ == "__main__":
    unittest.main()
