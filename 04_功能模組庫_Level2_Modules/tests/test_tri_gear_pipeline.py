#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Pytest suite for PHANToM Grid Tri-Gear Hackathon Championship Pipeline.
Validates the end-to-end meshing: MOD_72 -> MOD_74 -> MOD_73 -> Backward Chaining.
"""
import sys
from pathlib import Path

# Add scripts directory to path
SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from tri_gear_championship_pipeline import execute_tri_gear_championship_loop


def test_tri_gear_championship_pipeline():
    receipt = execute_tri_gear_championship_loop("TEST_CHAMPION_SUITE")
    assert receipt["status"] == "ALL_GEARS_MESHED_AND_VERIFIED"
    assert receipt["gear1_mod_72"]["status"] == "PRODUCTION_READY"
    assert receipt["gear1_mod_72"]["golden_path"] == "VERIFIED"
    assert receipt["gear2_mod_74"]["status"] == "PRODUCTION_READY"
    assert receipt["gear2_mod_74"]["visible_nodes"] <= 4
    assert receipt["gear3_mod_73"]["status"] == "PRODUCTION_READY"
    assert receipt["gear3_mod_73"]["estimated_seconds"] <= 240.0
    assert receipt["backward_chaining"] == "VERIFIED_120S_DEMO_SCOPE_LOCKED"
    assert len(receipt["terminal_output_guarantee"]) == 5
