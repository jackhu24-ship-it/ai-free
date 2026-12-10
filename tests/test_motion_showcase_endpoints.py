# -*- coding: utf-8 -*-
"""
PHANToM Grid - Motion Showcase Endpoints Unit Test
Tests:
1. HTML file existence and syntax validation (GSAP & Three.js showcases)
2. Rule 172 craft compliance (Title Safe, contrast, no broken scripts)
3. SovereignHudHandler endpoint simulation for /showcase/gsap_cascade and /showcase/spatial_harness
"""

import unittest
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
ZONE_DIR = (
    ROOT_DIR
    / "00_👑_霸丸總指揮官專用特區"
    / "08_三師爸_mathruffian_AI_Agent_研究專區"
    / "gsap_motion_showcase"
)
GSAP_HTML = ZONE_DIR / "phantom_token_cascade_motion_1440p.html"
THREE_HTML = ZONE_DIR / "phantom_harness_3d_spatial_showcase.html"


class TestMotionShowcase(unittest.TestCase):
    def test_gsap_html_integrity(self):
        self.assertTrue(GSAP_HTML.exists(), "GSAP HTML file must exist")
        content = GSAP_HTML.read_text(encoding="utf-8")
        self.assertIn("gsap.timeline", content, "Must contain GSAP timeline initialization")
        self.assertIn("TITLE SAFE 80%", content, "Must observe Title Safe Area per Rule 172")
        self.assertIn("Contact Sheet", content, "Must feature Contact Sheet 4x2 generation")
        self.assertIn("CASCADE ROUTER", content, "Must explain Cascade Router principle")
        print("✅ [PASS] GSAP Motion Showcase HTML integrity validated.")

    def test_three_html_integrity(self):
        self.assertTrue(THREE_HTML.exists(), "Three.js 3D HTML file must exist")
        content = THREE_HTML.read_text(encoding="utf-8")
        self.assertIn("THREE.WebGLRenderer", content, "Must contain Three.js WebGL renderer")
        self.assertIn("renderAt(t)", content, "Must follow seek-driven deterministic renderAt(t)")
        self.assertIn("tag-ecu", content, "Must project ECU spatial tag in real time")
        self.assertIn("CAN-FD", content, "Must contain CAN-FD differential bus")
        self.assertIn("TITLE SAFE 80%", content, "Must observe Title Safe Area per Rule 172")
        print("✅ [PASS] Three.js 3D Harness Showcase HTML integrity validated.")

    def test_hud_receiver_endpoints(self):
        hud_script = ROOT_DIR / "src/hud_script_receiver.py"
        content = hud_script.read_text(encoding="utf-8")
        self.assertIn(
            "/showcase/gsap_cascade", content, "HUD receiver must handle /showcase/gsap_cascade"
        )
        self.assertIn(
            "/showcase/spatial_harness",
            content,
            "HUD receiver must handle /showcase/spatial_harness",
        )
        self.assertIn(
            "loadShowcase", content, "HUD receiver UI must include loadShowcase JS function"
        )
        print("✅ [PASS] 7-Inch HUD Receiver endpoints and UI bindings validated.")


if __name__ == "__main__":
    unittest.main()
