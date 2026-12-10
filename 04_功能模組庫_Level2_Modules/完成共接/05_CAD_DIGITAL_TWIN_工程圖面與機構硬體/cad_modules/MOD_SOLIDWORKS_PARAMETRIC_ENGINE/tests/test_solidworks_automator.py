# -*- coding: utf-8 -*-
"""Unit tests for SolidWorksAutomator (PG-MOD-SW-AUTO)."""

import os
import sys

import pytest

# Ensure module path is importable
ENGINE_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "src", "engine")
)
if ENGINE_DIR not in sys.path:
    sys.path.insert(0, ENGINE_DIR)

from solidworks_automator import SolidWorksAutomator  # noqa: E402


def test_automator_simulation_mode():
    """Verify headless simulation mode generates valid block specs."""
    automator = SolidWorksAutomator(headless_simulation=True)
    res = automator.generate_parametric_block(
        length_m=0.10, width_m=0.10, thickness_m=0.02
    )

    assert res["status"] == "SUCCESS"
    assert res["mode"] == "SIMULATION"
    assert res["length_m"] == 0.10
    assert res["width_m"] == 0.10
    assert res["thickness_m"] == 0.02
    assert res["volume_m3"] == pytest.approx(0.10 * 0.10 * 0.02)
    assert res["feature"] == "FeatureExtrusion3"


def test_automator_invalid_dimensions():
    """Verify zero or negative dimensions are rejected with ValueError."""
    automator = SolidWorksAutomator(headless_simulation=True)

    with pytest.raises(ValueError):
        automator.generate_parametric_block(
            length_m=-0.10, width_m=0.10, thickness_m=0.02
        )

    with pytest.raises(ValueError):
        automator.generate_parametric_block(
            length_m=0.10, width_m=0.0, thickness_m=0.02
        )
