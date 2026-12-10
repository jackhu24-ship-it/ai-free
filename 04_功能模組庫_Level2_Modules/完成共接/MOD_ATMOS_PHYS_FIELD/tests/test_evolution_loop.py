"""
PHANToM GRID - PG-MOD-38-ATMOS-PHYS-FIELD
Unit Test Suite for AtmosEvolutionEngine (Evo-1 & Evo-3)
Compliance: ASIL-D Envelope | Pure ASCII | LoRA Event Verification
"""

import json
import shutil
import sys
from pathlib import Path

# Add src/engine to sys.path
ENGINE_DIR = Path(__file__).resolve().parent.parent / "src" / "engine"
sys.path.insert(0, str(ENGINE_DIR))

from evolution_loop import AtmosEvolutionEngine  # noqa: E402


def test_evolution_loop_calibration_and_lora():
    test_state_dir = Path(__file__).resolve().parent.parent / "output_artifacts" / "test_evo_state"
    if test_state_dir.exists():
        shutil.rmtree(test_state_dir)
    test_state_dir.mkdir(parents=True, exist_ok=True)

    engine = AtmosEvolutionEngine(state_dir=str(test_state_dir))

    # Test 1: Nominal with small residual (<0.02) -> no calibration, no lora
    res1 = engine.evolve_from_feedback(
        predicted_transmittance=0.85,
        observed_transmittance=0.86,
        max_wind_ms=20.0,
        damping_applied=1.0,
    )
    assert res1["residual_error"] == 0.01
    assert res1["calibrated_alpha"] == 0.0025
    assert not res1["lora_sample_recorded"]

    # Test 2: Significant residual (>0.02, >0.05) -> triggers calibration & LoRA
    res2 = engine.evolve_from_feedback(
        predicted_transmittance=0.80,
        observed_transmittance=0.86,
        max_wind_ms=25.0,
        damping_applied=1.0,
    )
    assert res2["residual_error"] == 0.06
    assert res2["calibrated_alpha"] != 0.0025
    assert res2["lora_sample_recorded"]  # abs(residual) > 0.05

    # Test 3: Extreme wind triggers 1.35x damping -> triggers lora sample
    res3 = engine.evolve_from_feedback(
        predicted_transmittance=0.80,
        observed_transmittance=0.81,
        max_wind_ms=62.0,
        damping_applied=1.35,
    )
    assert res3["lora_sample_recorded"]

    # Verify JSONL log
    lora_file = test_state_dir / "lora_distill_events.jsonl"
    assert lora_file.exists()
    with open(lora_file, "r", encoding="ascii") as f:
        lines = f.readlines()
    assert len(lines) == 2  # Test 2 and Test 3 recorded
    sample = json.loads(lines[-1])
    assert sample["module"] == "PG-MOD-38-ATMOS-PHYS-FIELD"
    assert sample["reflex_action"]["damping_factor"] == 1.35

    # Clean up test output
    shutil.rmtree(test_state_dir)
    print("[EVO-TEST-PASS] Evo-1 Calibration & Evo-3 LoRA Logging verified successfully.")


if __name__ == "__main__":
    test_evolution_loop_calibration_and_lora()
