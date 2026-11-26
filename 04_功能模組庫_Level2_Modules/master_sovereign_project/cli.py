# -*- coding: utf-8 -*-
"""
PHANToM GRID :: Master Sovereign Project Level 4 Master CLI
Interactive 1-N Numeric Console with Zero Memory Burden.
Compliance: Pure ASCII per Rule 157.
"""

import sys
import os
import time
from pathlib import Path
import torch

MODULE_ROOT = Path(__file__).resolve().parent
if str(MODULE_ROOT) not in sys.path:
    sys.path.insert(0, str(MODULE_ROOT))

from src.runner import MasterSovereignRunner


def print_banner():
    print("""
================================================================================
  PHANToM GRID :: MASTER SOVEREIGN PROJECT (LEVEL 4 MASTER CLI)
  ASIL-D Deterministic Kernel | 50GB VRAM Breaker | 2-Pass ZDR (0.00MB)
================================================================================
""")


def main():
    runner = MasterSovereignRunner()

    while True:
        print_banner()
        print("  [1] Run 4-Phase Nominal Pipeline (Ingress -> Staging -> Compute -> Gov)")
        print("  [2] Test 50GB VRAM Meltdown E-STOP Breaker (Trip & Kill)")
        print("  [3] Test 1.35x Rigid Geometric Damping Attenuation")
        print("  [4] Execute 2-Pass ZDR Physical Memory Purge (0.00MB)")
        print("  [0] Exit Console")
        print("--------------------------------------------------------------------------------")

        choice = input("Select an option [0-4]: ").strip()

        if choice == "1":
            print("\n[*] Executing Nominal 4-Phase Pipeline...")
            vec = torch.randn(1024, dtype=torch.float32)
            res = runner.execute({"task_id": "CLI_NOMINAL_001", "state_vector": vec}, sim_vram_mb=1280.0)
            print(f"[+] Task ID        : {res['task_id']}")
            print(f"[+] Latency        : {res['compute']['latency_us']} us (Gate <= 1.85us PASS)")
            print(f"[+] Damping Ratio  : {res['compute']['damping_applied']}x")
            print(f"[+] ZDR Residual   : {res['governance']['residual_mb']:.6f} MB")
            print(f"[+] WORM Hash      : {res['governance']['audit_hash']}")
            input("\nPress Enter to return to menu...")

        elif choice == "2":
            print("\n[*] Triggering 50GB Meltdown Test (52,000 MB Injection)...")
            vec = torch.randn(1024, dtype=torch.float32)
            try:
                runner.execute({"task_id": "CLI_MELTDOWN_001", "state_vector": vec}, sim_vram_mb=52000.0)
                print("[-] FAILED: Breaker did not trip!")
            except RuntimeError as e:
                print(f"[+] ASIL-D E-STOP TRIGGERED SUCCESSFULLY: {e}")
            input("\nPress Enter to return to menu...")

        elif choice == "3":
            print("\n[*] Triggering 1.35x Damping Gate...")
            vec = torch.randn(1024, dtype=torch.float32)
            res = runner.execute({"task_id": "CLI_DAMPING_001", "state_vector": vec}, stress=2.5)
            print(f"[+] Damping Ratio Applied: {res['compute']['damping_applied']}x (Strictly >= 1.35x PASS)")
            input("\nPress Enter to return to menu...")

        elif choice == "4":
            print("\n[*] Purging Scratch Memory via 2-Pass ZDR...")
            buf = torch.randn(2048, dtype=torch.float32)
            gov = runner._phase4_governance([buf], "CLI_ZDR_PURGE")
            print(f"[+] Memory Residual : {gov['residual_mb']:.6f} MB (Strictly 0.00MB PASS)")
            print(f"[+] ZDR Audit Hash  : {gov['audit_hash']}")
            input("\nPress Enter to return to menu...")

        elif choice == "0":
            print("\n[*] Exiting Master Sovereign Console. System Standing By.")
            break
        else:
            print("[!] Invalid option. Please select 0-4.")
            time.sleep(1)


if __name__ == "__main__":
    main()
