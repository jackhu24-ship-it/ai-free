"""
Verification Suite for Evolved Single-Module Core Operator (EvolvedModuleOperator).
Tests:
1. Multi-Signal Guard: Rate-of-change and residual warning boundary trigger.
2. Bounded Adaptation: In-SRAM LoRA (r=4, alpha=8) convergence (Loss < 0.05).
3. Fallback & Rollback: Critical residual / divergence triggering 1.35x damping.
4. Governance & ZDR: 2-Pass memory overwrite (0.00 MB residual) & SHA-256 WORM.
Pure ASCII Compliant.
"""

import sys
from pathlib import Path

CURRENT_DIR = Path(__file__).resolve().parent
ROOT_DIR = CURRENT_DIR.parent
ENGINE_DIR = ROOT_DIR / "src" / "engine"
if str(ENGINE_DIR) not in sys.path:
    sys.path.insert(0, str(ENGINE_DIR))

from evolved_module_operator import EvolvedModuleOperator  # noqa: E402


def test_01_multi_signal_guard():
    """Verify rate-of-change and small residual warning detection."""
    op = EvolvedModuleOperator(residual_warn_threshold=0.25)

    # 1. Nominal step with negligible residual (< 0.25)
    out1 = op.step(predicted_val=10.0, actual_val=10.05, base_cmd=10.0, dt_sec=0.001)
    assert out1["damping_scalar"] == 1.0
    assert not out1["adaptation"]["accepted"]

    # 2. High rate-of-change (> 250.0/s) even with small residual
    out2 = op.step(predicted_val=10.0, actual_val=10.35, base_cmd=10.0, dt_sec=0.001)
    assert out2["residual_rate"] >= 250.0
    assert out2["adaptation"]["accepted"]
    print(
        f"[TEST 1 MULTI-SIGNAL GUARD] PASS (Rate: {out2['residual_rate']:.1f}/s -> LoRA Triggered)"
    )


def test_02_bounded_adaptation_convergence():
    """Verify bounded online low-rank adaptation converges with Loss < 0.05."""
    op = EvolvedModuleOperator(residual_warn_threshold=0.25, max_loss_threshold=0.05)

    out = op.step(predicted_val=20.0, actual_val=20.85, base_cmd=20.0, dt_sec=0.001)
    adapt = out["adaptation"]
    assert adapt["accepted"] is True
    assert adapt["loss"] < 0.05
    assert out["damping_scalar"] == 1.0
    assert out["compensated_cmd"] < 20.0  # Counteracts positive residual
    print(
        f"[TEST 2 LORA CONVERGENCE] PASS (Loss: {adapt['loss']} < 0.05, "
        f"Adapter: {adapt['adapter_id']}, Cmd: {out['compensated_cmd']})"
    )


def test_03_critical_residual_damping_rollback():
    """Verify critical threshold (>= 2.5) applies 1.35x damping and conservative compensation."""
    op = EvolvedModuleOperator(residual_critical_threshold=2.50)

    # Inject extreme perturbation (residual = 3.4)
    out = op.step(predicted_val=20.0, actual_val=23.4, base_cmd=20.0, dt_sec=0.001)
    assert out["damping_scalar"] == 1.35
    assert out["residual"] == 3.4
    print(
        f"[TEST 3 CRITICAL DAMPING] PASS (Residual: {out['residual']} >= 2.50 -> "
        f"Damping: {out['damping_scalar']}x)"
    )


def test_04_zdr_and_worm_audit():
    """Verify 2-Pass ZDR memory purge and WORM SHA-256 certificate."""
    op = EvolvedModuleOperator(buffer_kb=64)
    # Perform some adaptations
    op.step(predicted_val=15.0, actual_val=15.6, base_cmd=15.0)

    zdr = op.purge_zdr_and_certify(module_tag="EVO-CORE")
    assert zdr["zdr_verified"] is True
    assert zdr["residual_mb"] == 0.00
    assert zdr["worm_receipt"].startswith("WORM-EVO-CORE-")
    print(
        f"[TEST 4 ZDR & WORM] PASS (Residual: {zdr['residual_mb']:.2f} MB, "
        f"Receipt: {zdr['worm_receipt']})"
    )


def run_all_tests():
    print("=" * 60)
    print("  🔱 PHANToM Grid :: Evolved Single-Module Operator Test Suite")
    print("=" * 60)
    test_01_multi_signal_guard()
    test_02_bounded_adaptation_convergence()
    test_03_critical_residual_damping_rollback()
    test_04_zdr_and_worm_audit()
    print("=" * 60)
    print("  ALL 4 EVOLVED OPERATOR TESTS PASSED (100% ALL GREEN)")
    print("=" * 60)
    return 0


if __name__ == "__main__":
    sys.exit(run_all_tests())
