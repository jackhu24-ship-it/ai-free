"""Unit tests for RDQ 4-Quadrant Requirement Exploration Spec Gate."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.engine.rdq_quadrant_gate import (  # noqa: E402
    MAX_QUESTIONS_PER_ROUND,
    MAX_ROUNDS,
    compile_spec_card,
    detect_domains,
    generate_rdq_interview_round,
)


class TestRDQQuadrantGate(unittest.TestCase):
    def test01_domain_detection_and_question_cap(self) -> None:
        doms = detect_domains("Build a PPTX pitch deck with motion video and PII blind audit")
        self.assertIn("PPT_PITCH", doms)
        self.assertIn("CINEMA_MEDIA", doms)
        self.assertIn("CLOUD_PRIVACY", doms)

        r1 = generate_rdq_interview_round(
            "Build a PPTX pitch deck with PII blind audit",
            round_num=1,
            stated_knowns=["12-slide 16:9 widescreen"],
            stated_unknowns=["Which theme skin?"],
        )
        self.assertLessEqual(len(r1["questions"]), MAX_QUESTIONS_PER_ROUND)
        self.assertEqual(r1["round"], 1)
        quads = {q["quadrant"] for q in r1["questions"]}
        self.assertIn("Q2_CLARIFY", quads)
        self.assertTrue("Q3_EXCAVATE" in quads or "Q4_RISK_PROBE" in quads)

    def test02_round_cap_enforced(self) -> None:
        with self.assertRaises(ValueError):
            generate_rdq_interview_round("Test", round_num=MAX_ROUNDS + 1)

    def test03_compile_spec_card_worm_hash(self) -> None:
        card = compile_spec_card(
            project_name="PG-MOD-53 Motion Upgrade",
            confirmed=["Single-source PPTX + HyperFrames MP4"],
            assumptions=["Windows 11 + Python 3.12"],
            adopted=["Strip CJK charset hints", "Cap motion slides <= 4"],
            excluded=["Classroom quiz grading"],
            acceptance_criteria=["Gate 1 19/19 PASS", "ZDR 0.00 MB"],
            rounds_completed=2,
        )
        self.assertEqual(len(card["spec_sha256"]), 64)
        self.assertEqual(card["rounds_completed"], 2)


if __name__ == "__main__":
    unittest.main(verbosity=2)
