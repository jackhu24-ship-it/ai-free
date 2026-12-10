# -- coding: utf-8 --
"""
PHANToM Grid - Step 4 Black-Box Task Runner (Nominal + Chaos + ZDR)
MOD_C1_UI_TELEMETRY_BRIDGE
"""
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.runner import MOD_C1_UI_TelemetryBridgeRunner


def run_ss_blackbox_scenarios() -> None:
    runner = MOD_C1_UI_TelemetryBridgeRunner()

    # Scenario A: 25-cycle Nominal Telemetry Bridge
    for i in range(25):
        res = runner.process_telemetry_cycle(
            raw_telemetry={
                "timestamp": f"2026-12-05T13:20:{i:02d}Z",
                "brain_slot": (i % 5) + 1,
                "vram_gb": 12.5 + (i * 0.1),
                "latency_us": 1.15,
                "zdr_residual_mb": 0.0,
                "engine_core": "RUST_CORE",
            },
            trigger_report=(i == 24),
        )
        assert res["phase4_governance"]["zdr_residual_mb"] == 0.0

    # Scenario B: 25-cycle Synthetic Chaos Telemetry Flood
    rng = random.Random(2026)
    for i in range(25):
        res = runner.process_telemetry_cycle(
            raw_telemetry={
                "timestamp": f"2026-12-05T13:21:{i:02d}Z",
                "brain_slot": rng.randint(0, 5),
                "vram_gb": rng.uniform(0.5, 49.5),
                "latency_us": rng.uniform(0.2, 1.85),
                "zdr_residual_mb": 0.0,
                "engine_core": "DUAL_BRAIN",
            },
            trigger_report=False,
        )
        assert res["phase1_ingress"]["vram_gb"] <= 50.0
        assert res["phase4_governance"]["zdr_residual_mb"] == 0.0

    print("[SCENARIO A & B 100% SS-PASS] 50/50 Cycles Verified with 0.00 MB 2-Pass ZDR.")


if __name__ == "__main__":
    run_ss_blackbox_scenarios()
