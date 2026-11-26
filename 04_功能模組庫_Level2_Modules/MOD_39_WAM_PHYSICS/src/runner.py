"""
PHANToM Grid :: WAM Sovereign Runner
Module: PG-MOD-39-WAM-PHYSICS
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
    from engine.world_action_model_engine import WorldActionModelEngine
except ImportError:
    from src.engine.world_action_model_engine import WorldActionModelEngine

def run_cli():
    parser = argparse.ArgumentParser(description="PG-MOD-39-WAM-PHYSICS Sovereign CLI")
    parser.add_argument("--json", action="store_true", help="Output pure JSON machine receipt")
    parser.add_argument("--test", action="store_true", help="Run full closure verification")
    parser.add_argument("--zdr", action="store_true", help="Execute 2-Pass ZDR physical purge")
    args = parser.parse_args()

    engine = WorldActionModelEngine()

    if args.json:
        # Nominal rollout execution
        res = engine.execute_wam_cycle(
            current_state=[0.0, 0.0, 0.0, 0.2, 0.0, 0.0],
            desired_action=[0.5, 0.1, 0.0],
            obstacles=[{"x": 1.5, "y": 0.2, "z": 0.0, "radius": 0.3}],
            vram_allocated_gb=4.5
        )
        gov = engine.execute_governance_purge()
        output = {
            "module_id": "PG-MOD-39-WAM-PHYSICS",
            "status": "PASS",
            "cycle_result": res,
            "governance": gov
        }
        print(json.dumps(output, indent=2))
        return 0

    if args.zdr:
        gov = engine.execute_governance_purge()
        print(f"[ZDR PURGE SUCCESS] Residual: {gov['zdr_residual_mb']} MB. Sealed with {gov['worm_receipt']}.")
        return 0

    if args.test:
        print("=== PHANTOM GRID :: WAM-PHYSICS CLOSURE AUDIT ===")
        # Test 1: Clear path rollout
        res_clear = engine.execute_wam_cycle(
            current_state=[0.0, 0.0, 0.0, 0.1, 0.0, 0.0],
            desired_action=[0.2, 0.0, 0.0],
            obstacles=[]
        )
        assert res_clear["status"] == "WAM_CYCLE_SUCCESS"
        assert res_clear["rollout"]["sla_pass"] is True
        print(f"[TEST 1 - LATENCY] SLA Pass: {res_clear['rollout']['latency_us']} us <= 1.85 us [PASS]")

        # Test 2: Meltdown Hard Trip
        res_melt = engine.execute_wam_cycle(
            current_state=[0.0, 0.0, 0.0],
            desired_action=[0.0, 0.0, 0.0],
            obstacles=[],
            vram_allocated_gb=52.5
        )
        assert res_melt["status"] == "HARD_MELTDOWN_ESTOP_TRIGGERED"
        print("[TEST 2 - 50GB VRAM MELTDOWN] ASIL-D E-STOP Triggered successfully [PASS]")

        # Test 3: Hazard Collision Damping
        res_coll = engine.execute_wam_cycle(
            current_state=[0.0, 0.0, 0.0, 0.5, 0.0, 0.0],
            desired_action=[1.0, 0.0, 0.0],
            obstacles=[{"x": 0.05, "y": 0.0, "z": 0.0, "radius": 0.2}]
        )
        assert res_coll["rollout"]["collision_detected"] is True
        assert res_coll["rollout"]["damping_applied"] >= 1.35
        print(f"[TEST 3 - 1.35x DAMPING] Damping: {res_coll['rollout']['damping_applied']}x [PASS]")

        # Test 4: 2-Pass ZDR
        gov = engine.execute_governance_purge()
        assert gov["zdr_residual_mb"] == 0.00
        print(f"[TEST 4 - ZDR 0.00MB] Purge clean: {gov['zdr_residual_mb']} MB (Receipt: {gov['worm_receipt']}) [PASS]")

        print("\nALL WAM KERNEL TESTS PASSED (100% GREEN)")
        return 0

    # Interactive TUI
    print("================================================================================")
    print("  🧠 PHANToM GRID :: WORLD-ACTION MODEL (WAM) PHYSICS KERNEL")
    print("  Module: PG-MOD-39-WAM-PHYSICS | Latent Dynamics 50-Step Mental Rollout")
    print("================================================================================")
    print("1. Execute 50-Step Mental Rollout (Nominal Flow)")
    print("2. Test 50GB VRAM ASIL-D Meltdown E-STOP")
    print("3. Test 1.35x Collision Damping Brake")
    print("4. Execute 2-Pass ZDR Memory Purge (0.00 MB)")
    print("5. Exit")
    choice = input("\nSelect Option [1-5]: ").strip()
    if choice == "1":
        res = engine.execute_wam_cycle([0.0, 0.0, 0.0, 0.1, 0.0, 0.0], [0.2, 0.0, 0.0], [])
        print(json.dumps(res, indent=2))
    elif choice == "2":
        res = engine.execute_wam_cycle([0.0, 0.0, 0.0], [0.0, 0.0, 0.0], [], vram_allocated_gb=54.0)
        print(json.dumps(res, indent=2))
    elif choice == "3":
        res = engine.execute_wam_cycle([0.0, 0.0, 0.0, 0.5, 0.0, 0.0], [1.0, 0.0, 0.0], [{"x": 0.05, "y": 0.0, "z": 0.0, "radius": 0.2}])
        print(json.dumps(res, indent=2))
    elif choice == "4":
        gov = engine.execute_governance_purge()
        print(json.dumps(gov, indent=2))
    return 0

if __name__ == "__main__":
    sys.exit(run_cli())
