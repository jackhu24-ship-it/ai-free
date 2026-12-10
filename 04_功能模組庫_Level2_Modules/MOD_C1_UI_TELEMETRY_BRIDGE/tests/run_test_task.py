# -- coding: utf-8 --
"""
PHANToM Grid - Step 4 Black-Box Task Runner (Nominal + Chaos + SEU + ZDR)
MOD_C1_UI_TELEMETRY_BRIDGE
"""
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.runner import ChronoForensicsRunnerSS

def run_ss_blackbox_scenarios() -> None:
    runner = ChronoForensicsRunnerSS(hardware_mode="SIL_MOCK")

    # Scenario A: 25-cycle Nominal 4D Causal Audit
    for i in range(25):
        vec = [0.5, 1.0, 1.5, 2.0]
        res = runner.run_cycle(
            epoch_label=f"NEXUS_1994_SEQ_{i:02d}",
            tmr_channels=[vec, list(vec), list(vec)],
            perturbation=[0.0, 0.0, 0.0, 0.0],
            simulated_vram_gb=14.0,
        )
        assert res["zdr_dod_3pass_residual_mb"] == 0.0

    # Scenario B: 25-cycle Synthetic EMI, Gravity-Drift & SEU Chaos Flood
    rng = random.Random(2026)
    for i in range(25):
        base = [0.5, 1.0, 1.5, 2.0]
        corrupted = [0.5, 1.0, 88.8, 2.0] if (i % 3 == 0) else list(base)
        chaos_vec = [rng.uniform(-0.35, 0.35) for _ in range(4)]
        res = runner.run_cycle(
            epoch_label=f"NEXUS_30AD_CHAOS_{i:02d}",
            tmr_channels=[base, list(base), corrupted],
            perturbation=chaos_vec,
            simulated_vram_gb=24.6,
        )
        assert res["latency_us"] <= 1.85
        assert res["zdr_dod_3pass_residual_mb"] == 0.0

    print("[SCENARIO A & B 100% SS-PASS] 50/50 Cycles Verified with 0.00 MB DoD 3-Pass ZDR.")


if __name__ == "__main__":
    run_ss_blackbox_scenarios()
