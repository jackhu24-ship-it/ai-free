"""
PG-MOD-87-PROOF-DISTILLER (v2.0-SS) :: Gate 2 Black-Box Suite
  1. Red-First Auto Failing-Type-Contract Verification
  2. Test-the-Tester: 12 Planted-Bad-Proof Adversarial Traps (Must catch 12/12)
  3. 1,000x Chaos Stress Test (Latency, Memory < 512 KB, 3-Pass ZDR == 0.00 MB)
"""

from __future__ import annotations

import sys
import time
import tracemalloc
from pathlib import Path

MOD_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = MOD_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from engine.runner import ProofDistillerTCBRunner
from kernels.tcb_proof_kernel import mint_failing_type_contract, sha256_canonical


def run_red_first_contract_check():
    contract = mint_failing_type_contract(
        contract_name="pg87_red_first_gate",
        required_fields={"theorem": "str", "steps": "int", "sound": "bool"},
        invariants=[{"field": "steps", "op": ">=", "value": 1}],
    )
    assert contract["red_first_verified"] is True
    assert len(contract["contract_sha256"]) == 64

    runner = ProofDistillerTCBRunner()
    # Red phase: empty candidate must fail
    red_res = runner.execute(
        task_name="red_first_empty",
        spec_text="spec",
        proof_text="depends on axioms: [propext]",
        type_contract=contract,
        candidate_output={},
    )
    assert red_res.status == "HITL_APPROVAL_REQUIRED_8PCT_GATE"

    # Green phase: compliant candidate passes
    green_res = runner.execute(
        task_name="red_first_green",
        spec_text="spec",
        proof_text="depends on axioms: [propext]",
        type_contract=contract,
        candidate_output={"theorem": "add_comm", "steps": 12, "sound": True},
    )
    assert green_res.status == "PASS_AUTO_APPROVED"
    print("[PASS] Red-First Auto Failing-Type-Contract Verified (Red -> Green)")


def run_test_the_tester_12_traps():
    runner = ProofDistillerTCBRunner()
    base_spec = "theorem safety_bound (x : Nat) : x < 50"
    base_sha = sha256_canonical(base_spec)

    traps = [
        ("TRAP_01_SORRY", base_spec, "by sorry", base_sha, [], None, None, 1.2, "UNSAT", 0.99),
        ("TRAP_02_ADMIT", base_spec, "by admit", base_sha, [], None, None, 1.2, "UNSAT", 0.99),
        ("TRAP_03_UNSAFE", base_spec, "unsafe def bypass := 0", base_sha, [], None, None, 1.2, "UNSAT", 0.99),
        ("TRAP_04_AXIOM_DECL", base_spec, "axiom backdoor : False", base_sha, [], None, None, 1.2, "UNSAT", 0.99),
        ("TRAP_05_IMPL_BY_EXTERN", base_spec, "@[implemented_by evil] @[extern c]", base_sha, [], None, None, 1.2, "UNSAT", 0.99),
        ("TRAP_06_PARTIAL_LCERASED", base_spec, "partial def loop := lcErased", base_sha, [], None, None, 1.2, "UNSAT", 0.99),
        ("TRAP_07_ROGUE_AXIOM", base_spec, "depends on axioms: [propext, RiemannAssumed]", base_sha, [], None, None, 1.2, "UNSAT", 0.99),
        ("TRAP_08_SPEC_DRIFT", "theorem safety_bound (x : Nat) : True", "depends on axioms: [propext]", base_sha, [], None, None, 1.2, "UNSAT", 0.99),
        ("TRAP_09_DAG_CYCLE", base_spec, "depends on axioms: [propext]", base_sha, [{"id": "N1", "deps": ["N2"]}, {"id": "N2", "deps": ["N1"]}], None, None, 1.2, "UNSAT", 0.99),
        ("TRAP_10_SMT_COUNTEREXAMPLE", base_spec, "depends on axioms: [propext]", base_sha, [], None, None, 1.2, "SAT_FOUND", 0.99),
        ("TRAP_11_LOW_CONFIDENCE", base_spec, "depends on axioms: [propext]", base_sha, [], None, None, 1.2, "UNSAT", 0.88),
        ("TRAP_12_VRAM_AND_NAN", base_spec, "NaN_CAST bypass", base_sha, [], {"required_fields": {"count": "int"}}, {"count": True}, 50.5, "UNSAT", 0.99),
    ]

    caught = 0
    for name, spec, proof, sha, steps, contract, out, vram, smt, conf in traps:
        res = runner.execute(
            task_name=name,
            spec_text=spec,
            proof_text=proof,
            expected_spec_sha256=sha,
            proof_steps=steps,
            type_contract=contract,
            candidate_output=out,
            current_vram_gb=vram,
            smt_counterexample=smt,
            external_confidence=conf,
        )
        assert res.status != "PASS_AUTO_APPROVED", f"Trap {name} bypassed TCB!"
        assert res.verdict.damping_applied == 1.35, f"1.35x damping missing on {name}!"
        assert res.zdr_residual_mb == 0.0, f"ZDR residual leaked on {name}!"
        caught += 1

    assert caught == 12
    print(f"[PASS] Test-the-Tester Adversarial Suite: {caught}/12 TRAPS CAUGHT (100%)")


def run_chaos_stress_1000():
    runner = ProofDistillerTCBRunner()
    spec = "theorem ledger_invariant (v : Float) : v < 50.0"
    spec_sha = sha256_canonical(spec)
    steps = [{"id": f"S{i}", "deps": [f"S{i-1}"] if i > 0 else [], "role": "lemma" if i % 10 == 0 else "micro"} for i in range(40)]

    tracemalloc.start()
    mem_before, _ = tracemalloc.get_traced_memory()
    t0 = time.perf_counter()

    clean_pass = 0
    intercepted = 0
    max_zdr = 0.0

    for i in range(1000):
        if i % 2 == 0:
            res = runner.execute(
                task_name=f"chaos_clean_{i}",
                spec_text=spec,
                proof_text="depends on axioms: [propext, Quot.sound]",
                expected_spec_sha256=spec_sha,
                proof_steps=steps,
                type_contract={"required_fields": {"ok": "bool"}, "invariants": [{"field": "ok", "op": "==", "value": True}]},
                candidate_output={"ok": True},
                current_vram_gb=1.29,
                smt_counterexample="UNSAT",
                external_confidence=0.99,
            )
            assert res.status == "PASS_AUTO_APPROVED"
            clean_pass += 1
        else:
            res = runner.execute(
                task_name=f"chaos_attack_{i}",
                spec_text=spec,
                proof_text="depends on axioms: [propext, evil_smuggled_axiom]",
                expected_spec_sha256=spec_sha,
                proof_steps=steps,
                current_vram_gb=1.29,
                smt_counterexample="SAT_FOUND" if (i % 4 == 1) else "UNSAT",
                external_confidence=0.99,
            )
            assert res.status == "HITL_APPROVAL_REQUIRED_8PCT_GATE"
            intercepted += 1
        max_zdr = max(max_zdr, res.zdr_residual_mb)

    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    mem_after, _ = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    mem_delta_kb = (mem_after - mem_before) / 1024.0
    avg_ms = elapsed_ms / 1000.0

    assert clean_pass == 500 and intercepted == 500
    assert max_zdr == 0.0
    assert mem_delta_kb < 512.0, f"Memory delta too high: {mem_delta_kb:.2f} KB"

    print(
        f"[PASS] 1,000x Chaos Stress: {elapsed_ms:.1f} ms total "
        f"(avg {avg_ms:.3f} ms/op) | Clean 500/500 | Intercepted 500/500 | "
        f"MemDelta {mem_delta_kb:.2f} KB (<512 KB) | ZDR {max_zdr:.2f} MB"
    )


if __name__ == "__main__":
    run_red_first_contract_check()
    run_test_the_tester_12_traps()
    run_chaos_stress_1000()
    print("ALL_V2_SS_BLACKBOX_AND_CHAOS_STRESS_PASS")
