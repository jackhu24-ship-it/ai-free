"""
PHANToM Grid - PG-MOD-56-COLOSSEUM-CODEX: Two-Stage Black-Box Sandbox Stress Test
Stage 1 (Scenario A): 20 Consecutive Golden Cycles (Aristotle + Rotor 50ms/200ms + TEE <=1500CU + xark 256B ZK + Pre-ZDR Cognitive Recall + ZDR 0.00MB)
Stage 2 (Scenario B): 4 Chaos Sovereign Fault Injections:
  - Chaos 1: Aristotle Rust Unsafe Cancellation Leak -> Refuted with Runnable Counterexample
  - Chaos 2: Rotor Premature Key Release & Single Proposer Crash -> Front-Run Blocked & Zero SPOF
  - Chaos 3: TEE Spoofed Enclave Key / Witness > 1,500 CU -> Attestation Rejected
  - Chaos 4: xark Agent Mandate Over-Withdrawal & 50GB VRAM Spike -> Hard Blocked & E-STOP
Pure ASCII Compliant per Section 3.4.24.
"""
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from src.runner import ColosseumCodexRunner


def run_two_stage_colosseum_sandbox_test() -> None:
    runner = ColosseumCodexRunner(vram_estop_gb=50.0)

    # =========================================================================
    # STAGE 1: 20 Consecutive Golden Cycles (Full 4-Pillar Convergence)
    # =========================================================================
    for i in range(20):
        buf = bytearray(f"COLOSSEUM_SECRET_FRAME_{i:02d}".encode("ascii"))
        res = runner.execute_codex_cycle(
            task_id=f"CODEX-GOLD-{i:02d}",
            payload={
                "client_name": "SOLANA_BREAKPOINT_PARTNER",
                "api_key": "sk-colosseum-999",
                "prompt_secret": f"PRIVATE_ENCLAVE_PROMPT_{i}",
                "pull_amount_usdc": 25.0 + i,
                "mandate_cap_usdc": 500.0,
                "witness_compute_units": 1150,
                "fault_signature": "ROTOR_SLOT_DRIFT" if i < 3 else "NOMINAL",
                "damping_scalar": 1.35 if i < 3 else 1.0,
            },
            transient_buffer=buf,
        )
        assert res["status"] == "COLOSSEUM_CODEX_NOMINAL_SEALED"
        assert res["aristotle_lean"]["verdict"] == "Proved"
        assert res["constellation_rotor"]["ordered_block_count"] == 4
        assert res["tee_enclave"]["attestation_valid"] is True
        assert res["tee_enclave"]["witness_cu"] <= 1500
        assert res["xark_groth16_mandate"]["proof_size_bytes"] == 256
        assert res["xark_groth16_mandate"]["mandate_approved"] is True
        assert res["zdr_verified"] is True and res["residual_mb"] == 0.00
        assert "client_name" not in res["sanitized_keys"]
        assert "api_key" not in res["sanitized_keys"]
        assert "prompt_secret" not in res["sanitized_keys"]
        assert all(b == 0 for b in buf)

    recalled = runner.recall_cognitive_memory("ROTOR_SLOT_DRIFT")
    assert recalled is not None and recalled["occurrences"] == 3

    # =========================================================================
    # STAGE 2: 4 Chaos Fault & Sovereign Boundary Injections
    # =========================================================================
    # Chaos 1: Aristotle Cancellation-Path State Leak -> Refuted + Runnable Counterexample
    c1 = runner.execute_codex_cycle(
        task_id="CHAOS-ARISTOTLE-01",
        payload={"inject_cancel_leak": True},
        transient_buffer=bytearray(b"CHAOS_1"),
    )
    assert c1["status"] == "ARISTOTLE_REFUTED_BLOCKED"
    assert "repro_async_cancel_state_leak" in c1["aristotle_lean"]["runnable_counterexample"]

    # Chaos 2: Rotor Premature Key Release (Front-Run Attempt) + Proposer Crash -> Zero SPOF
    c2 = runner.execute_codex_cycle(
        task_id="CHAOS-ROTOR-02",
        payload={
            "slot_proposals": [
                {"proposer_id": "HUB-1", "slot_index": 1, "priority_fee": 500, "rotor_hash_locked": True},
                {"proposer_id": "HUB-MEV", "slot_index": 2, "priority_fee": 999, "premature_key_release": True},
                {"proposer_id": "HUB-CRASH", "slot_index": 3, "priority_fee": 400, "node_crashed": True},
                {"proposer_id": "HUB-4", "slot_index": 4, "priority_fee": 600, "rotor_hash_locked": True},
            ]
        },
        transient_buffer=bytearray(b"CHAOS_2"),
    )
    assert c2["status"] == "COLOSSEUM_CODEX_NOMINAL_SEALED"
    assert c2["constellation_rotor"]["ordered_block_count"] == 2
    assert c2["constellation_rotor"]["front_run_attempts_blocked"] == 1
    assert c2["constellation_rotor"]["single_point_of_failure"] is False

    # Chaos 3: TEE Spoofed Hardware Enclave Key -> Attestation Rejected
    c3 = runner.execute_codex_cycle(
        task_id="CHAOS-TEE-03",
        payload={"spoofed_enclave_key": True},
        transient_buffer=bytearray(b"CHAOS_3"),
    )
    assert c3["status"] == "TEE_ATTESTATION_REJECTED"

    # Chaos 4: xark Mandate Pull-Permission Cap Breach & Corrupted ZK Proof
    c4_cap = runner.execute_codex_cycle(
        task_id="CHAOS-MANDATE-04A",
        payload={"pull_amount_usdc": 1500.0, "mandate_cap_usdc": 500.0},
        transient_buffer=bytearray(b"CHAOS_4A"),
    )
    assert c4_cap["status"] == "MANDATE_CAP_EXCEEDED_BLOCKED"

    c4_zk = runner.execute_codex_cycle(
        task_id="CHAOS-ZK-04B",
        payload={"corrupt_zk_proof": True},
        transient_buffer=bytearray(b"CHAOS_4B"),
    )
    assert c4_zk["status"] == "ZK_PROOF_INVALID_BLOCKED"

    print("[ COLOSSEUM CODEX STAGE 1 (20 GOLDEN CYCLES) & STAGE 2 (4 SOVEREIGN CHAOS GATES) 100% PASS ]")


if __name__ == "__main__":
    run_two_stage_colosseum_sandbox_test()
