"""
PHANToM Grid - PG-MOD-56-COLOSSEUM-CODEX
Step 3: Four Sovereign Hard-Gate Atomic Closure Verification Suite.
Pure ASCII Compliant per Section 3.4.24.
"""
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from src.runner import ColosseumCodexRunner


def test_four_sovereign_gates_closure() -> None:
    runner = ColosseumCodexRunner(vram_estop_gb=50.0)

    # Gate 1: Nominal 4-Pillar Pass (Aristotle Proved + Rotor 200ms Merge + TEE <=1500CU + xark 256B ZK + ZDR 0.00MB)
    b1 = bytearray(b"NOMINAL_COLOSSEUM_BUFFER")
    r1 = runner.execute_codex_cycle(
        task_id="CLOSURE-NOMINAL-01",
        payload={
            "client_name": "CONFIDENTIAL_SOLANA_LAB",
            "prompt_secret": "TOP_SECRET_ALPHA_WEIGHTS",
            "pull_amount_usdc": 150.0,
            "mandate_cap_usdc": 500.0,
            "witness_compute_units": 1200,
            "fault_signature": "ROTOR_JITTER_COMPENSATED",
            "damping_scalar": 1.35,
        },
        transient_buffer=b1,
    )
    assert r1["status"] == "COLOSSEUM_CODEX_NOMINAL_SEALED"
    assert r1["aristotle_lean"]["verdict"] == "Proved"
    assert r1["constellation_rotor"]["merge_window_ms"] == 200
    assert r1["tee_enclave"]["witness_cu"] <= 1500
    assert r1["xark_groth16_mandate"]["proof_size_bytes"] == 256
    assert r1["residual_mb"] == 0.00
    assert all(b == 0 for b in b1)
    assert "client_name" not in r1["sanitized_keys"]
    assert "prompt_secret" not in r1["sanitized_keys"]
    recalled = runner.recall_cognitive_memory("ROTOR_JITTER_COMPENSATED")
    assert recalled is not None and recalled["recommended_damping"] == 1.35

    # Gate 2: Aristotle Rust-to-Lean Refuted + Runnable Counterexample Generation
    b2 = bytearray(b"ARISTOTLE_BUG_BUFFER")
    r2 = runner.execute_codex_cycle(
        task_id="CLOSURE-ARISTOTLE-02",
        payload={"inject_rounding_drift": True},
        transient_buffer=b2,
    )
    assert r2["status"] == "ARISTOTLE_REFUTED_BLOCKED"
    assert r2["aristotle_lean"]["verdict"] == "Refuted"
    assert "repro_fixed_point_rounding_drift" in r2["aristotle_lean"]["runnable_counterexample"]
    assert r2["damping_scalar"] == 1.35
    assert all(b == 0 for b in b2)

    # Gate 3: TEE Hardware Attestation Breach (>1,500 CU) & xark Mandate Cap Breach
    b3 = bytearray(b"TEE_MANDATE_BUFFER")
    r3_tee = runner.execute_codex_cycle(
        task_id="CLOSURE-TEE-03A",
        payload={"witness_compute_units": 1850},
        transient_buffer=b3,
    )
    assert r3_tee["status"] == "TEE_ATTESTATION_REJECTED"
    assert all(b == 0 for b in b3)

    b3_zk = bytearray(b"MANDATE_CAP_BUFFER")
    r3_zk = runner.execute_codex_cycle(
        task_id="CLOSURE-MANDATE-03B",
        payload={"pull_amount_usdc": 950.0, "mandate_cap_usdc": 500.0},
        transient_buffer=b3_zk,
    )
    assert r3_zk["status"] == "MANDATE_CAP_EXCEEDED_BLOCKED"
    assert all(b == 0 for b in b3_zk)

    # Gate 4: 50GB VRAM E-STOP + 100% Pure ASCII Check across all Spec, Diagram, and Config files
    b4 = bytearray(b"VRAM_ESTOP_BUFFER")
    r4_vram = runner.execute_codex_cycle(
        task_id="CLOSURE-VRAM-04",
        payload={"vram_used_gb": 51.4},
        transient_buffer=b4,
    )
    assert r4_vram["status"] == "ESTOP_VRAM_50GB_TRIPPED"
    assert all(b == 0 for b in b4)

    root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    for rel in (
        "README.md",
        "config/task_spec.yaml",
        "docs/SPEC_56_COLOSSEUM_CODEX.md",
        "docs/TABLE_01_DEFENSE_MATRIX.md",
        "diagrams/01_colosseum_topology.mmd",
        "diagrams/02_rotor_consensus_seq.mmd",
        "diagrams/03_aristotle_lean_fsm.mmd",
        "diagrams/04_tee_xark_mandates_safety.mmd",
    ):
        with open(os.path.join(root, rel), "r", encoding="utf-8") as fh:
            assert fh.read().isascii(), f"Non-ASCII detected in {rel}"

    print("[ PG-MOD-56 STEP 3 FOUR SOVEREIGN GATES ATOMIC CLOSURE 100% PASS - ZDR 0.00MB ]")


if __name__ == "__main__":
    test_four_sovereign_gates_closure()
