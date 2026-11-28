import tempfile
from pathlib import Path
from src.runner import StatelessAntiOverloadRunner
from src.kernels.hysteresis_overload_kernel import VRAMMeltdownError


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)
        runner = StatelessAntiOverloadRunner(base / "scratch")

        # Track 1: Scenario A - 50 Consecutive Stateless Golden Cycles
        for i in range(50):
            out = runner.execute_cycle(
                {
                    "task_id": f"GOLDEN-{i:03d}",
                    "prior_context": {"stale_topic": f"old_{i}"},
                    "requested_modules": ["PG-MOD-48"],
                    "is_deterministic_macro": (i % 2 == 0),
                    "vram_gb": 18.5,
                    "retry_loop": 0,
                    "raw_pressure": 0.25,
                },
                base / "audit",
            )
            assert out["receipt"]["zdr_residual_mb"] == 0.00
            assert out["compute"]["rebirth_triggered"] is False

        # Track 2: Scenario B - Chaos Chronic Fatigue + Loop >= 3 Auto-Rebirth + 50GB Fuse
        chaos_fatigue = runner.execute_cycle(
            {
                "task_id": "CHAOS-FATIGUE-01",
                "requested_modules": ["PG-MOD-48"],
                "vram_gb": 47.5,
                "retry_loop": 3,
                "raw_pressure": 0.90,
            },
            base / "audit",
        )
        assert chaos_fatigue["compute"]["damping_scalar"] == 1.35
        assert chaos_fatigue["compute"]["rebirth_triggered"] is True
        assert chaos_fatigue["receipt"]["zdr_residual_mb"] == 0.00

        tripped = False
        try:
            runner.execute_cycle({"task_id": "CHAOS-VRAM-52GB", "vram_gb": 52.0}, base / "audit")
        except VRAMMeltdownError:
            tripped = True
        assert tripped

    print("[ ALL 4 TASKS PASSED - PRODUCTION READY ]")


if __name__ == "__main__":
    main()
