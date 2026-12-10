# -*- coding: utf-8 -*-
"""
STAGE 1 FUNCTIONAL UNIT TESTS
PHANTOM GRID :: SOVEREIGN UNIFIED CITADEL (pg-master)
TASK-PG-2026-023
"""

import sys
import subprocess
from pathlib import Path
import pytest

D = Path(__file__).resolve().parent
PROJECT_ROOT = D.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from tools.phantom_grid_master.phantom_grid_master import (
    SovereignCitadel,
    generate_constellation_svg
)


def test_citadel_registry_loading():
    citadel = SovereignCitadel(PROJECT_ROOT)
    assert len(citadel.registry) >= 19
    names = [w.get("cli") for w in citadel.registry]
    assert "pg-bms" in names
    assert "pg-radio" in names
    assert "pg-agent" in names


def test_citadel_status_metrics():
    citadel = SovereignCitadel(PROJECT_ROOT)
    status = citadel.get_status()
    assert status["total_weapons"] >= 19
    assert status["sealed_weapons"] >= 5
    assert status["overall_readiness_pct"] > 50.0
    assert len(status["weapons"]) == status["total_weapons"]


def test_citadel_run_tool_unregistered():
    citadel = SovereignCitadel(PROJECT_ROOT)
    code = citadel.run_tool("pg-nonexistent-tool", ["--help"])
    assert code == 1


def test_citadel_run_tool_valid():
    citadel = SovereignCitadel(PROJECT_ROOT)
    code = citadel.run_tool("pg-bms", ["info"])
    assert code == 0


def test_generate_constellation_svg(tmp_path):
    svg_path = tmp_path / "test_constellation.svg"
    out = generate_constellation_svg(str(svg_path))
    assert Path(out).exists()
    content = Path(out).read_text(encoding="utf-8")
    assert "<svg" in content
    assert "SOVEREIGN UNIFIED CITADEL" in content
    assert "PHANTOM" in content
    assert "CITADEL" in content


def test_citadel_cli_execution():
    script = D / "phantom_grid_master.py"
    r = subprocess.run(
        [sys.executable, "-X", "utf8", str(script), "info"],
        capture_output=True, text=True, encoding="utf-8", errors="replace", check=True
    )
    assert "SOVEREIGN UNIFIED CITADEL" in r.stdout

    r_status = subprocess.run(
        [sys.executable, "-X", "utf8", str(script), "status"],
        capture_output=True, text=True, encoding="utf-8", errors="replace", check=True
    )
    assert "[CITADEL STATUS]" in r_status.stdout
