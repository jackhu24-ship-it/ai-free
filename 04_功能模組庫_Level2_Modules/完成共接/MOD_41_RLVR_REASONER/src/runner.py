"""
PHANToM Grid :: RLVR Reasoner Sovereign Runner
Module: PG-MOD-41-RLVR-REASONER
Level 4 Sovereign CLI Controller
Usage:
    python runner.py --json
    python runner.py --test
    python runner.py --zdr
    python runner.py (interactive mode)
"""

import os
import sys
import json
import argparse

current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.insert(0, current_dir)
sys.path.insert(0, parent_dir)

try:
    from engine.rlvr_reasoning_engine import RLVRReasoningEngine
except ImportError:
    from src.engine.rlvr_reasoning_engine import RLVRReasoningEngine

def run_cli():
    parser = argparse.ArgumentParser(description="PG-MOD-41-RLVR-REASONER Sovereign CLI")
    parser.add_argument("--json", action="store_true", help="Output pure JSON machine receipt")
    parser.add_argument("--test", action="store_true", help="Run full closure verification")
    parser.add_argument("--zdr", action="store_true", help="Execute 2-Pass ZDR physical purge")
    args = parser.parse_args()

    engine = RLVRReasoningEngine()

    if args.json:
        # Sample Self-Play Problem: Wire harness resistance calculation
        target = 42.0
        candidates = [42.0, 41.99, 42.0, 38.5]
        res = engine.execute_self_play_cycle(
            problem_seed="HARNESS_RESISTANCE_PROBLEM_001",
            target_ground_truth=target,
            candidate_answers=candidates,
            vram_allocated_gb=1.8
        )
        gov = engine.execute_governance_purge()
        output = {
            "module_id": "PG-MOD-41-RLVR-REASONER",
            "status": "PASS",
            "self_play_result": res,
            "governance": gov
        }
        print(json.dumps(output, indent=2))
        return 0

    if args.zdr:
        gov = engine.execute_governance_purge()
        print(f"[ZDR PURGE SUCCESS] Residual: {gov['zdr_residual_mb']} MB. Sealed with {gov['worm_receipt']}.")
        return 0

    if args.test:
        print("=== PHANTOM GRID :: RLVR-REASONER CLOSURE AUDIT ===")
        # Test 1: Verifiable Reward Attribution & SLA
        target = 10.0
        candidates = [10.0, 8.5, 10.0, 12.0]
        res_nom = engine.execute_self_play_cycle("GEO_INTERSECT", target, candidates)
        assert res_nom["status"] == "RLVR_CYCLE_SUCCESS"
        assert res_nom["kernel_result"]["pass_count"] == 2
        assert res_nom["kernel_result"]["fail_count"] == 2
        assert res_nom["kernel_result"]["sla_pass"] is True
        print(f"[TEST 1 - VERIFIABLE REWARDS & SLA] Pass: {res_nom['kernel_result']['pass_count']}/4 | Latency: {res_nom['kernel_result']['latency_us']} us <= 1.85 us [PASS]")

        # Test 2: 50GB Meltdown Gate
        res_melt = engine.execute_self_play_cycle("OOM_SEED", target, candidates, vram_allocated_gb=53.0)
        assert res_melt["status"] == "HARD_MELTDOWN_ESTOP_TRIGGERED"
        print("[TEST 2 - 50GB VRAM MELTDOWN] ASIL-D E-STOP Hard Trip [PASS]")

        # Test 3: Exploration Entropy Damping
        assert res_nom["kernel_result"]["damping_applied"] >= 1.35
        print(f"[TEST 3 - 1.35x DAMPING] Damping: {res_nom['kernel_result']['damping_applied']}x [PASS]")

        # Test 4: 2-Pass ZDR
        gov = engine.execute_governance_purge()
        assert gov["zdr_residual_mb"] == 0.00
        print(f"[TEST 4 - ZDR 0.00MB] Purge clean: {gov['zdr_residual_mb']} MB (Receipt: {gov['worm_receipt']}) [PASS]")

        print("\nALL RLVR REASONER TESTS PASSED (100% GREEN)")
        return 0

    # Interactive TUI
    print("================================================================================")
    print("  🧠 PHANToM GRID :: GRPO SANDBOX SELF-PLAY & RLVR REASONING ENGINE")
    print("  Module: PG-MOD-41-RLVR-REASONER | Zero-Data Autonomous Causal Evolution")
    print("================================================================================")
    print("1. Execute Self-Play Cycle (Verifiable Sandbox +1/-1)")
    print("2. Test 50GB VRAM ASIL-D Meltdown E-STOP")
    print("3. Execute 2-Pass ZDR Memory Purge (0.00 MB)")
    print("4. Exit")
    choice = input("\nSelect Option [1-4]: ").strip()
    if choice == "1":
        res = engine.execute_self_play_cycle("DEMO_SEED", 100.0, [100.0, 99.0, 100.0, 105.0])
        print(json.dumps(res, indent=2))
    elif choice == "2":
        res = engine.execute_self_play_cycle("DEMO_SEED", 100.0, [100.0], vram_allocated_gb=56.0)
        print(json.dumps(res, indent=2))
    elif choice == "3":
        gov = engine.execute_governance_purge()
        print(json.dumps(gov, indent=2))
    return 0

if __name__ == "__main__":
    sys.exit(run_cli())
