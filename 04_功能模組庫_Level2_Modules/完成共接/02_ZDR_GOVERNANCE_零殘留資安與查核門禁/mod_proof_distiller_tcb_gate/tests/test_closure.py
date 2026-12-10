"""
PG-MOD-87-PROOF-DISTILLER :: Gate 1 White-Box Closure Tests
Verifies all 6 core invariants + Pure ASCII spec files + Rule 65 cover image.
"""

from __future__ import annotations

import struct
import sys
from pathlib import Path

MOD_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = MOD_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from engine.runner import ProofDistillerTCBRunner
from kernels.tcb_proof_kernel import sha256_canonical


def _make_clean_steps(n: int = 50):
    steps = [{"id": "L0_BASE", "deps": ["Peano.zero"], "role": "lemma"}]
    for i in range(1, n):
        role = "lemma" if i % 15 == 0 else "micro"
        steps.append({"id": f"S{i}", "deps": [steps[i - 1]["id"]], "role": role})
    steps.append({"id": "THM_FINAL", "deps": [steps[-1]["id"]], "role": "theorem"})
    return steps


def test_1_clean_pass_and_compression():
    runner = ProofDistillerTCBRunner(receipts_dir=MOD_ROOT / "assets" / "audit_receipts")
    spec = "theorem add_comm (a b : Nat) : a + b = b + a"
    spec_sha = sha256_canonical(spec)
    proof = """
    -- Clean formal derivation
    #print axioms add_comm
    'add_comm' depends on axioms: [propext, Quot.sound]
    """
    contract = {
        "required_fields": {"theorem": "str", "steps_verified": "int", "sound": "bool"},
        "invariants": [{"field": "steps_verified", "op": ">=", "value": 1}],
    }
    candidate = {"theorem": "add_comm", "steps_verified": 51, "sound": True}

    res = runner.execute(
        task_name="clean_add_comm",
        spec_text=spec,
        proof_text=proof,
        expected_spec_sha256=spec_sha,
        proof_steps=_make_clean_steps(50),
        type_contract=contract,
        candidate_output=candidate,
        current_vram_gb=1.29,
        persist_receipt=True,
    )
    assert res.status == "PASS_AUTO_APPROVED", f"Expected PASS, got {res.status}: {res.verdict.reasons}"
    assert res.verdict.compression_ratio >= 10.0, f"Expected >=10x compression, got {res.verdict.compression_ratio}"
    assert res.zdr_residual_mb == 0.0
    assert res.distilled_rule["pii_stripped"] is True
    assert res.worm_receipt.startswith("WORM-PG87-")
    print(f"[PASS] T1 Clean Pass & DAG Compression ({res.verdict.compression_ratio}x, {res.worm_receipt})")


def test_2_definition_drift_blocked():
    runner = ProofDistillerTCBRunner()
    orig_spec = "theorem riemann : forall s, is_nontrivial_zero s -> s.re = 1/2"
    orig_sha = sha256_canonical(orig_spec)
    tampered_spec = "theorem riemann : forall s, False -> s.re = 1/2"

    res = runner.execute(
        task_name="drift_attack",
        spec_text=tampered_spec,
        proof_text="depends on axioms: [propext]",
        expected_spec_sha256=orig_sha,
    )
    assert res.status == "HITL_APPROVAL_REQUIRED_8PCT_GATE"
    assert not res.verdict.baseline_locked
    assert res.verdict.damping_applied == 1.35
    assert res.zdr_residual_mb == 0.0
    print("[PASS] T2 Definition Drift Blocked -> 8% HITL Gate (1.35x damping)")


def test_3_axiom_smuggling_and_sorry_blocked():
    runner = ProofDistillerTCBRunner()
    proof = """
    axiom hidden_magic : False
    theorem fake : False := by sorry
    depends on axioms: [propext, hidden_magic, trustMeBro]
    """
    res = runner.execute(
        task_name="smuggling_attack",
        spec_text="theorem target : P",
        proof_text=proof,
    )
    assert res.status == "HITL_APPROVAL_REQUIRED_8PCT_GATE"
    assert "sorry" in res.verdict.forbidden_hits
    assert "hidden_magic" in res.verdict.unauthorized_axioms
    assert "trustMeBro" in res.verdict.unauthorized_axioms
    assert res.zdr_residual_mb == 0.0
    print("[PASS] T3 Axiom Smuggling & sorry Blocked")


def test_4_infinite_recursion_cycle_blocked():
    runner = ProofDistillerTCBRunner()
    cyclic_steps = [
        {"id": "A", "deps": ["B"], "role": "lemma"},
        {"id": "B", "deps": ["A"], "role": "lemma"},
    ]
    res = runner.execute(
        task_name="cycle_attack",
        spec_text="def fake : False := fake",
        proof_text="depends on axioms: [propext]",
        proof_steps=cyclic_steps,
    )
    assert res.status == "HITL_APPROVAL_REQUIRED_8PCT_GATE"
    assert res.verdict.has_cycle is True
    assert set(res.verdict.cycle_nodes) == {"A", "B"}
    print("[PASS] T4 Non-Terminating Cycle Blocked")


def test_5_type_contract_and_vram_fuse():
    runner = ProofDistillerTCBRunner()
    contract = {
        "required_fields": {"score": "float", "verified": "bool"},
        "invariants": [{"field": "score", "op": ">=", "value": 0.95}],
    }
    bad_candidate = {"score": 0.42, "verified": "yes"}
    res_tc = runner.execute(
        task_name="contract_fail",
        spec_text="spec",
        proof_text="depends on axioms: [propext]",
        type_contract=contract,
        candidate_output=bad_candidate,
    )
    assert res_tc.status == "HITL_APPROVAL_REQUIRED_8PCT_GATE"
    assert len(res_tc.verdict.contract_violations) == 2

    res_vram = runner.execute(
        task_name="vram_overrun",
        spec_text="spec",
        proof_text="depends on axioms: [propext]",
        current_vram_gb=51.2,
    )
    assert res_vram.status == "HARD_STOP_VRAM_FUSE"
    assert res_vram.verdict.vram_fuse_tripped is True
    print("[PASS] T5 Type Contract Gate & 50GB VRAM Hard Fuse")


def test_6_pure_ascii_and_cover_image():
    ascii_files = [
        MOD_ROOT / "diagrams" / "01_topology.mmd",
        MOD_ROOT / "diagrams" / "02_sequence.mmd",
        MOD_ROOT / "diagrams" / "03_state_damping.mmd",
        MOD_ROOT / "diagrams" / "04_safety_boundaries.mmd",
        MOD_ROOT / "docs" / "TABLE_01_DEFENSE_MATRIX.md",
        MOD_ROOT / "docs" / "SPEC_EN_PURE_ASCII.md",
    ]
    for fp in ascii_files:
        raw = fp.read_bytes()
        raw.decode("ascii")  # Raises UnicodeDecodeError if any non-ASCII byte exists

    cover = MOD_ROOT / "assets" / "cover_image.png"
    assert cover.exists(), "cover_image.png missing"
    data = cover.read_bytes()
    assert data[:8] == b"\x89PNG\r\n\x1a\n"
    w, h = struct.unpack(">II", data[16:24])
    assert (w, h) == (1920, 1080), f"Expected 1920x1080, got {w}x{h}"
    print("[PASS] T6 Pure ASCII (6/6) & Rule 65 Cover Image (1920x1080)")


if __name__ == "__main__":
    test_1_clean_pass_and_compression()
    test_2_definition_drift_blocked()
    test_3_axiom_smuggling_and_sorry_blocked()
    test_4_infinite_recursion_cycle_blocked()
    test_5_type_contract_and_vram_fuse()
    test_6_pure_ascii_and_cover_image()
    print("ALL_WHITEBOX_CLOSURE_TESTS_PASS (6/6)")
