import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
# -*- coding: utf-8 -*-
"""Step 3 Atomic Four-Gate Closure Verification Test for Smart Wearables."""
import pytest
from src.runner import CommercialWearablesRunner

def test_nominal_macro_latency():
    runner = CommercialWearablesRunner()
    res = runner.execute_pipeline({"vram_gb": 12.0, "nonce": 1, "ppg_hz": 120.0})
    assert res["status"] == "SUCCESS"
    assert res["compute"]["latency_us"] <= 1.85
    assert res["compute"]["damping_mode"] == "NOMINAL_1.00X"

def test_hard_vram_meltdown():
    runner = CommercialWearablesRunner()
    with pytest.raises(RuntimeError, match="HARD_MELTDOWN"):
        runner.execute_pipeline({"vram_gb": 52.5, "nonce": 2})

def test_ppg_overload_damping_jump():
    runner = CommercialWearablesRunner()
    res = runner.execute_pipeline({"vram_gb": 15.0, "nonce": 3, "ppg_hz": 600.0})
    assert res["compute"]["damping_mode"] == "RIGID_1.35X"
    assert res["compute"]["is_overload"] is True

def test_zdr_and_worm_proof():
    runner = CommercialWearablesRunner()
    res = runner.execute_pipeline({"vram_gb": 14.0, "nonce": 4, "ppg_hz": 100.0})
    receipt = res["receipt"]
    assert receipt["audit"] == "WORM_WEARABLE_PASS"
    assert receipt["zdr_residual_mb"] == 0.0
    assert len(receipt["sha256"]) == 64
