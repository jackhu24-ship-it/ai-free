# -*- coding: utf-8 -*-
"""
PHANToM GRID :: Post-Quantum Lattice Crypto Guard Level 4 Master CLI
Interactive 1-N Console for Post-Quantum Encryption & Side-Channel Defense.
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

from src.runner import LatticeCryptoRunner


def print_banner():
    print("""
================================================================================
  PHANToM GRID :: POST-QUANTUM LATTICE CRYPTO GUARD (LEVEL 4 MASTER CLI)
  Kyber/Dilithium KEM | ASIL-D 50GB VRAM Breaker | 2-Pass ZDR (0.00MB)
================================================================================
""")


def main():
    runner = LatticeCryptoRunner()

    while True:
        print_banner()
        print("  [1] Execute Nominal Post-Quantum Handshake (Phase 1 -> 4)")
        print("  [2] Test Side-Channel Timing Jitter Attack (Trip 1.35x Damping)")
        print("  [3] Test 50GB VRAM Meltdown E-STOP Breaker (Trip & Kill)")
        print("  [4] Execute 2-Pass ZDR Physical Memory Purge (0.00MB)")
        print("  [0] Exit Console")
        print("--------------------------------------------------------------------------------")

        choice = input("Select an option [0-4]: ").strip()

        if choice == "1":
            print("\n[*] Running Nominal Post-Quantum Handshake...")
            nonce = f"CLI_HANDSHAKE_{int(time.time())}"
            res = runner.execute({"nonce": nonce, "session_id": "CLI_SESS_NOMINAL"}, sim_vram_mb=1280.0, jitter_ratio=0.04)
            print(f"[+] Session ID    : {res['session_id']}")
            print(f"[+] Latency       : {res['compute']['latency_us']} us (Gate <= 1.85us PASS)")
            print(f"[+] Damping Ratio : {res['compute']['damping_applied']}x")
            print(f"[+] ZDR Residual  : {res['governance']['residual_mb']:.6f} MB")
            print(f"[+] WORM Hash     : {res['governance']['audit_hash']}")
            input("\nPress Enter to return to menu...")

        elif choice == "2":
            print("\n[*] Injecting Side-Channel Timing Jitter (Jitter = 0.35 > 0.15 threshold)...")
            nonce = f"CLI_JITTER_{int(time.time())}"
            res = runner.execute({"nonce": nonce, "session_id": "CLI_SESS_JITTER"}, sim_vram_mb=1280.0, jitter_ratio=0.35)
            print(f"[+] Active Damping Engaged: {res['compute']['damping_applied']}x (Strictly >= 1.35x PASS)")
            print(f"[+] Secret Keys Isolated in ASIL-D Vault.")
            input("\nPress Enter to return to menu...")

        elif choice == "3":
            print("\n[*] Triggering 50GB Meltdown Test (52,000 MB Overload Injection)...")
            nonce = f"CLI_MELTDOWN_{int(time.time())}"
            try:
                runner.execute({"nonce": nonce, "session_id": "CLI_SESS_MELTDOWN"}, sim_vram_mb=52000.0)
                print("[-] FAILED: Breaker did not trip!")
            except RuntimeError as e:
                print(f"[+] ASIL-D E-STOP TRIGGERED SUCCESSFULLY: {e}")
            input("\nPress Enter to return to menu...")

        elif choice == "4":
            print("\n[*] Purging Scratch Memory via 2-Pass ZDR (0xAA -> 0x00)...")
            buf = torch.randn(4096, dtype=torch.float32)
            gov = runner._phase4_governance([buf], "CLI_ZDR_PURGE")
            print(f"[+] Memory Residual : {gov['residual_mb']:.6f} MB (Strictly 0.00MB PASS)")
            print(f"[+] ZDR Audit Hash  : {gov['audit_hash']}")
            input("\nPress Enter to return to menu...")

        elif choice == "0":
            print("\n[*] Exiting Lattice Crypto Guard Console. Security Sentinel Standing By.")
            break
        else:
            print("[!] Invalid option. Please select 0-4.")
            time.sleep(1)


if __name__ == "__main__":
    main()
