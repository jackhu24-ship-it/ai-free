"""Unit tests for PG-MOD-53 v12.0.0 YAML Design Contract & HyperFrames Video Linter."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.engine.yaml_style_and_video_contract import (  # noqa: E402
    extract_slide_comments,
    lint_hyperframes_video_layer,
    validate_yaml_design_contract,
)


class TestYamlAndVideoContractV12(unittest.TestCase):
    def test01_valid_yaml_design_contract(self) -> None:
        doc = """
style:
  bg: "#121212"
  fg: "#F2F0EA"
  accent: "#FF7A1A"
  heading_pt: 44
  body_pt: 20
layout:
  output_mode: plate
execution:
  parallel_subagents: 6
"""
        res = validate_yaml_design_contract(doc)
        self.assertTrue(res["valid"])
        self.assertGreaterEqual(res["contrast_ratio"], 14.0)

    def test02_bad_yaml_contract_rejected(self) -> None:
        bad = """
style:
  bg: "#FFFFFF"
  fg: "#DDDDDD"
  heading_pt: 28
  body_pt: 12
layout:
  output_mode: invalid_mode
execution:
  parallel_subagents: 12
"""
        res = validate_yaml_design_contract(bad)
        self.assertFalse(res["valid"])
        self.assertEqual(len(res["errors"]), 5)

    def test03_hyperframes_video_linter_catches_all_traps(self) -> None:
        good_html = (
            '<div class="wrapper">'
            '<video id="v1" class="clip" muted data-start="1.0" data-duration="5.0" src="clip.mp4"></video>'
            "</div>"
        )
        self.assertTrue(lint_hyperframes_video_layer(good_html)["passed"])

        bad_html = (
            '<div data-start="0" data-duration="8">'
            '<video class="clip" src="clip.mp4"></video>'
            "</div>"
        )
        res = lint_hyperframes_video_layer(bad_html)
        self.assertFalse(res["passed"])
        joined = " ".join(res["errors"])
        self.assertIn("media_missing_id", joined)
        self.assertIn("video_missing_muted", joined)
        self.assertIn("video_missing_timing", joined)
        self.assertIn("video_nested_in_timed_element", joined)

    def test04_open_slide_comment_extraction(self) -> None:
        src = "// @slide-comment(hero-title): shrink headline to 44pt\n// @slide-comment(kpi-card): change accent to #FF7A1A"
        comments = extract_slide_comments(src)
        self.assertEqual(len(comments), 2)
        self.assertEqual(comments[0]["target"], "hero-title")


if __name__ == "__main__":
    unittest.main(verbosity=2)
