#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PHANToM Grid - Level 4 Sovereign CLI for PG-MOD-54 Adversarial Dreaming Engine.
Provides interactive menu and zero-burden automated dreaming workflows.
Strictly Pure ASCII Compliant.
"""

import sys
from pathlib import Path

# Add src to sys.path
_src_dir = Path(__file__).resolve().parent / "src"
if str(_src_dir) not in sys.path:
    sys.path.insert(0, str(_src_dir))

from adversarial_dreaming_engine import AdversarialDreamingEngine  # noqa: E402


def show_menu():
    print("=" * 60)
    print("  PHANToM Grid :: PG-MOD-54 ADVERSARIAL DREAMING CONSOLE")
    print("=" * 60)
    print("1. Run Motor Thermal Runaway Dreaming Rollout")
    print("2. Run CAN-FD Bus Storm Dreaming Rollout")
    print("3. Run Tactile Slip Rollout & Distill 1.35x Damping")
    print("4. Verify 2-Pass ZDR Memory Purge (0.00 MB)")
    print("5. Full Autonomous Nighttime Dream Cycle")
    print("0. Exit Console")
    print("=" * 60)


def main():
    engine = AdversarialDreamingEngine(current_vram_gb=9.2)
    while True:
        show_menu()
        choice = input("Select Option (0-5): ").strip()
        if choice == "0":
            print("[+] Exiting PG-MOD-54 Console.")
            break
        elif choice == "1":
            print("[*] Generating Motor Thermal Runaway Stress...")
            perturb = engine.generate_red_team_perturbations("thermal_runaway")
            res = engine.run_cosmos_rollout(perturb, steps=50)
            print(f"[+] Rollout Done: Instability={res['instability_detected']}")
            rule = engine.distill_damping_countermeasure(res)
            if rule:
                print(f"[+] Distilled 1.35x Rule: {rule['rule_id']}")
        elif choice == "2":
            print("[*] Generating CAN-FD Bus Storm Stress...")
            perturb = engine.generate_red_team_perturbations("can_fd_jitter")
            res = engine.run_cosmos_rollout(perturb, steps=50)
            print(f"[+] Rollout Done: Instability={res['instability_detected']}")
        elif choice == "3":
            print("[*] Generating Manipulator Tactile Slip Stress...")
            perturb = engine.generate_red_team_perturbations("tactile_slip")
            res = engine.run_cosmos_rollout(perturb, steps=50)
            rule = engine.distill_damping_countermeasure(res)
            print(f"[+] Distilled Rule: {rule}")
        elif choice == "4":
            print("[*] Executing 2-Pass ZDR Wipe...")
            buf = bytearray(b"DREAM_SCRATCH_PAYLOAD_BUFFER" * 100)
            receipt = engine.execute_2pass_zdr(buf)
            print(f"[+] ZDR Complete: Residual={receipt['residual_mb']}MB")
            print(f"[+] WORM Receipt: {receipt['worm_receipt']}")
        elif choice == "5":
            print("[*] Initiating Full Autonomous Nighttime Cycle...")
            for scen in ["thermal_runaway", "can_fd_jitter", "tactile_slip"]:
                p = engine.generate_red_team_perturbations(scen)
                r = engine.run_cosmos_rollout(p, steps=50)
                engine.distill_damping_countermeasure(r)
            buf = bytearray(b"FULL_CYCLE_BUFFER" * 200)
            z = engine.execute_2pass_zdr(buf)
            print(f"[+] Full Cycle Sealed! Distilled Rules={len(engine.distilled_rules)}")
            print(f"[+] ZDR Receipt={z['worm_receipt']}")
        else:
            print("[-] Invalid option. Please select 0-5.")


if __name__ == "__main__":
    main()
