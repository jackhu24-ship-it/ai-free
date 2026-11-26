#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Official 10-Drawer Tournament Compliance Gate Audit for 202611_Mozilla_Otari_LLM_Gateway_Hackathon."""
from pathlib import Path

T_ROOT = Path(__file__).resolve().parent


def run_all_gates() -> None:
    required_files = [
        "match_manifest.yaml",
        "README.md",
        "00_INSTANT_ACCESS_START_HERE.md",
        "01_Specs/SPEC_PG_MOD_30_MOZILLA_OTARI.md",
        "01_Specs/01_System_Architecture_and_Spec.md",
        "01_Specs/02_Competition_Strategy_and_Pitch.md",
        "01_Specs/03_Official_Rules_and_Requirements.md",
        "01_Specs/table1_resource_defense_matrix.csv",
        "01_Specs/01_system_topology.png",
        "01_Specs/02_lifecycle_sequence.png",
        "01_Specs/03_state_machine.png",
        "01_Specs/04_safety_boundary.png",
        "02_SourceCode/main.py",
        "02_SourceCode/LICENSE",
        "02_SourceCode/src/runner.py",
        "03_CoverImage_16x9/cover_image_16x9.png",
        "04_Slides_PDF/pitch_deck.pdf",
        "04_Slides_PDF/pitch_deck_structure.md",
        "05_DemoVideo_1440P/PHANTOM_GRID_Mozilla_Otari_Demo_1440P.mp4",
        "05_DemoVideo_1440P/demo_video_script_and_storyboard.md",
        "06_LiveApp/index.html",
        "06_LiveApp/deployment_guide.md",
        "07_SubmissionPackage/Official_Submission_Copy.md",
        "08_AuditReceipts/WORM-OTARI-67C879C157E1.json",
        "09_ChaosReports/chaos_benchmark_report.md",
        "10_Releases/release_manifest.md",
    ]
    for rel in required_files:
        p = T_ROOT / rel
        assert p.exists() and p.stat().st_size > 0, f"Missing or empty required deliverable: {rel}"
    print(f"[ALL 10 DRAWERS & {len(required_files)} OFFICIAL DELIVERABLES VERIFIED 100% PASS] -> 202611_Mozilla_Otari_LLM_Gateway_Hackathon")


if __name__ == "__main__":
    run_all_gates()
