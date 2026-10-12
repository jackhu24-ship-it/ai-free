# -*- coding: utf-8 -*-
"""
STAGE 2 MANDATORY CHAOS QUENCHING TEST SUITE (RULE 26)
PHANTOM GRID :: SOVEREIGN UNIFIED CITADEL (pg-master)
TASK-PG-2026-023
"""

import sys
import json
import random
from pathlib import Path
import pytest

D = Path(__file__).resolve().parent
PROJECT_ROOT = D.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from tools.phantom_grid_master.phantom_grid_master import (
    SovereignCitadel,
    generate_constellation_svg
)


def test_chaos_missing_armory_file(tmp_path):
    """Chaos: Registry file completely absent."""
    citadel = SovereignCitadel(tmp_path)
    status = citadel.get_status()
    assert status["total_weapons"] == 0
    assert status["overall_readiness_pct"] == 0.0


def test_chaos_corrupted_json_registry(tmp_path):
    """Chaos: Registry file contains malformed syntax."""
    armory_dir = tmp_path / "PHANTOM_ARMORY"
    armory_dir.mkdir(parents=True)
    bad_json = armory_dir / "armory_registry.json"
    bad_json.write_text("{this is corrupted invalid json content!!!", encoding="utf-8")
    
    citadel = SovereignCitadel(tmp_path)
    assert citadel.registry == []
    status = citadel.get_status()
    assert status["total_weapons"] == 0


def test_chaos_empty_weapon_entries(tmp_path):
    """Chaos: Registry contains entries missing essential keys."""
    armory_dir = tmp_path / "PHANTOM_ARMORY"
    armory_dir.mkdir(parents=True)
    reg_file = armory_dir / "armory_registry.json"
    reg_file.write_text(json.dumps({"weapons": [{}, {"name": None}, {"cli": ""}]}), encoding="utf-8")

    citadel = SovereignCitadel(tmp_path)
    status = citadel.get_status()
    assert status["total_weapons"] == 3
    assert len(status["weapons"]) == 3


def test_chaos_fuzz_tool_execution():
    """Chaos: Fuzzing tool execution with random binary, unicode, and escape strings."""
    citadel = SovereignCitadel(PROJECT_ROOT)
    rnd = random.Random(42)
    for _ in range(50):
        junk_name = "".join(chr(rnd.randint(0, 127)) for _ in range(16))
        code = citadel.run_tool(junk_name, ["--junk-arg"])
        assert code == 1  # Graceful rejection, no crash


def test_chaos_constellation_svg_with_zero_and_infinite_weapons(tmp_path):
    """Chaos: SVG generator with edge-case status payloads."""
    svg_zero = tmp_path / "zero.svg"
    generate_constellation_svg(str(svg_zero), {"weapons": [], "overall_readiness_pct": 0.0})
    assert svg_zero.exists()

    # 100 dummy weapons
    hundred_weapons = [{"cli": f"pg-test-{i}", "health_score": i} for i in range(100)]
    svg_hundred = tmp_path / "hundred.svg"
    generate_constellation_svg(str(svg_hundred), {"weapons": hundred_weapons, "overall_readiness_pct": 50.0})
    assert svg_hundred.exists()
