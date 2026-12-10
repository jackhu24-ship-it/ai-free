import tempfile
from pathlib import Path
from src.runner import NocturnalDreamDaemonRunner
from src.kernels.dream_sparring_kernel import DreamVRAMAbortError


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        b = Path(tmp)
        daemon = NocturnalDreamDaemonRunner(b / "scratch", b / "distilled_skills.jsonl")

        # Scenario A: 10 Nocturnal Dream Epochs (Golden Path)
        batch = [
            {"fault_signature": "THERMAL_HYSTERESIS_105C", "perturbation_magnitude": 1.05, "secret": "TOP_SECRET"},
            {"fault_signature": "UIA_TREE_DRIFT_RETRY", "perturbation_magnitude": 0.88, "password": "pw1"},
        ]
        for ep in range(10):
            res = daemon.run_dream_cycle(f"EPOCH-{ep:02d}", current_vram_gb=9.5, user_idle_sec=1200.0, scenarios=batch, audit_dir=b / "audit")
            assert res["status"] == "DREAM_SEALED"
            assert res["distilled_count"] == 2
            assert res["zdr_residual_mb"] == 0.00

        raw_skill_text = (b / "distilled_skills.jsonl").read_text(encoding="utf-8")
        assert "TOP_SECRET" not in raw_skill_text and "pw1" not in raw_skill_text

        # Scenario B: Chaos User Wake-Up Preemption + VRAM Busy Yield + 50GB Fuse
        r_active = daemon.run_dream_cycle("CHAOS-USER-BACK", current_vram_gb=7.0, user_idle_sec=12.0, scenarios=batch, audit_dir=b / "audit")
        assert r_active["status"] == "DEFERRED_USER_ACTIVE"

        r_busy = daemon.run_dream_cycle("CHAOS-GPU-BUSY", current_vram_gb=31.0, user_idle_sec=800.0, scenarios=batch, audit_dir=b / "audit")
        assert r_busy["status"] == "DEFERRED_VRAM_BUSY"

        tripped = False
        try:
            daemon.run_dream_cycle("CHAOS-50GB", current_vram_gb=51.0, user_idle_sec=800.0, scenarios=batch, audit_dir=b / "audit")
        except DreamVRAMAbortError:
            tripped = True
        assert tripped

    print("[ ALL 4 TASKS PASSED - PRODUCTION READY ]")


if __name__ == "__main__":
    main()
