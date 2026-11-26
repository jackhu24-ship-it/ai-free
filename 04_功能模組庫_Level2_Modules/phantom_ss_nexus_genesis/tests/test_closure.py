"""
Gate 1: Atomic Closure Verification (4 Hard Gates + Anti-Regression Customs)
"""
import os, sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from src.runner import SSNexusGenesisRunner

def test_gate1_atomic_closure():
    runner = SSNexusGenesisRunner()
    # 1. Autonomous Tool Genesis + Nominal SIL Compute
    r1 = runner.execute_pipeline({"capability": "custom_harmonic_damper"})
    assert r1["status"] == "KERNEL_COMPUTE_NOMINAL"
    assert r1["module_id"] == "PG-MOD-GEN-CUSTOM_HARMONI"
    assert r1["reflex_latency_us"] <= 1.85
    assert r1["zdr_verified"] is True and r1["residual_mb"] == 0.00

    # 2. Anti-Regression Dedup Check on 2nd Call
    r2 = runner.execute_pipeline({"capability": "custom_harmonic_damper"})
    assert r2["module_id"] == "PG-MOD-GEN-CUSTOM_HARMONI"
    assert r2["brain"] == "LOCAL_RUST_OLLAMA"

    # 3. 50GB VRAM & 210A Overcurrent Hard Fuse
    r3 = runner.execute_pipeline({"current_vram_gb": 50.5})
    assert r3["status"] == "HARD_CIRCUIT_BREAKER_ESTOP" and r3["estop_active"] is True

    # 4. In-SRAM Physics-LoRA Self-Healing & Pre-ZDR Skill Distillation
    r4 = runner.execute_pipeline({"target_torque_nm": 40.0, "actual_torque_nm": 49.0})
    assert r4["lora_healed"] is True and r4["damping_scalar"] == 1.35 and r4["learned_skills_count"] >= 1
    print("[GATE 1 PASSED] All 4 Hard Gates & Anti-Regression Customs Verified.")

if __name__ == "__main__":
    test_gate1_atomic_closure()
