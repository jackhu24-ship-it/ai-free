import tempfile
from pathlib import Path
from src.runner import SingularityPyO3Runner
from src.kernels.pyo3_zerocopy_bridge import PyO3VRAMMeltdownError


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        b = Path(tmp)
        runner = SingularityPyO3Runner(b / "scratch")

        # Scenario A: 200 High-Frequency Zero-Copy Cycles (Golden Path)
        payload = b"\x40" * 16384
        for i in range(200):
            rec = runner.run_zerocopy_cycle(f"ZC-{i:03d}", payload, vram_gb=14.2, step_ratio=(i % 10) / 10.0, audit_dir=b / "audit")
            assert rec["zdr_residual_mb"] == 0.00

        # Scenario B: Chaos Spike Damping + 50GB Fuse + NaN Rejection
        chaos = runner.run_zerocopy_cycle("CHAOS-SPIKE", b"\xF8" * 2048, vram_gb=38.0, step_ratio=0.66, audit_dir=b / "audit")
        assert chaos["compute"]["damped"] is True
        assert chaos["zdr_residual_mb"] == 0.00

        tripped = False
        try:
            runner.run_zerocopy_cycle("CHAOS-50GB", payload, vram_gb=51.5, step_ratio=0.2, audit_dir=b / "audit")
        except PyO3VRAMMeltdownError:
            tripped = True
        assert tripped

        nan_blocked = False
        try:
            runner.run_zerocopy_cycle("CHAOS-NAN", payload, vram_gb=float("nan"), step_ratio=0.2, audit_dir=b / "audit")
        except ValueError:
            nan_blocked = True
        assert nan_blocked

    print("[ ALL 4 TASKS PASSED - PRODUCTION READY ]")


if __name__ == "__main__":
    main()
