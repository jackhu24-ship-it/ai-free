import hashlib
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.engine.global_wakeup_orchestrator import OmegaSupremeBootloader
from src.kernels.cns_four_laws_kernel import IronLawViolationError


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        b = Path(tmp)
        canonical = b"charter_id: PG-MOD-00-V2-OMEGA-BOOTLOADER\n"
        sealed_sha = hashlib.sha256(canonical).hexdigest()
        cfg = b / "global_cns_charter.yaml"
        cfg.write_bytes(canonical)

        boot = OmegaSupremeBootloader(b / "mother", b / "sandbox", auto_spawn_daemons=False)

        # Scenario A: 40 Consecutive Omega Wakeups (Golden Path)
        for _ in range(40):
            rec = boot.execute_omega_wakeup(cfg, sealed_sha, canonical, b / "audit")
            assert rec["charter_integrity"]["tamper_detected"] is False
            assert rec["zdr_residual_mb"] == 0.00

        # Scenario B: Chaos Charter Tamper + All 4 Iron Law Breaches
        cfg.write_bytes(b"EVIL_OVERRIDE")
        healed = boot.execute_omega_wakeup(cfg, sealed_sha, canonical, b / "audit")
        assert healed["charter_integrity"]["tamper_detected"] is True
        assert cfg.read_bytes() == canonical

        violations = [
            {"is_local_mutation": True, "global_graph_built": False},
            {"is_bugfix_or_close": True, "has_failing_red_test": False},
            {"is_desktop_ui_action": True, "uses_screenshot_coord_guess": True},
            {"emitting_report": True, "has_human_30s_summary": False},
        ]
        blocked = 0
        for v in violations:
            try:
                boot.kernel.enforce_four_iron_laws(v)
            except IronLawViolationError:
                blocked += 1
        assert blocked == 4

    print("[ ALL 4 TASKS PASSED - PRODUCTION READY ]")


if __name__ == "__main__":
    main()
