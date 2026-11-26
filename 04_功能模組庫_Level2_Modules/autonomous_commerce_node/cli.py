#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PHANToM Grid - Level 4 Sovereign CLI for PG-MOD-55 Autonomous Commerce Node.
Provides interactive menu and zero-burden bot-to-bot commerce operations.
Strictly Pure ASCII Compliant.
"""

import sys
from pathlib import Path

# Add src to sys.path
_src_dir = Path(__file__).resolve().parent / "src"
if str(_src_dir) not in sys.path:
    sys.path.insert(0, str(_src_dir))

from autonomous_commerce_node_engine import AutonomousCommerceNodeEngine  # noqa: E402


def show_menu():
    print("=" * 60)
    print("  PHANToM Grid :: PG-MOD-55 AUTONOMOUS COMMERCE CONSOLE")
    print("=" * 60)
    print("1. Compute 4-Layer BOM for Drone Chassis (AL6061 + 5-Axis CNC)")
    print("2. Compute 4-Layer BOM for Satellite Wire Harness (Deutsch DT04)")
    print("3. Execute Bot-to-Bot Smart Contract Settlement")
    print("4. Verify 2-Pass ZDR Memory Purge (0.00 MB)")
    print("5. Full Autonomous Bot-to-Bot Commerce Run")
    print("0. Exit Console")
    print("=" * 60)


def main():
    engine = AutonomousCommerceNodeEngine(current_vram_gb=4.5)
    while True:
        show_menu()
        choice = input("Select Option (0-5): ").strip()
        if choice == "0":
            print("[+] Exiting PG-MOD-55 Console.")
            break
        elif choice == "1":
            payload = {
                "order_id": "ORD-DRONE-CHASSIS-001",
                "material": "AL6061",
                "material_qty": 3.5,
                "machining_operation": "5_AXIS_CNC",
                "machining_hours": 2.5,
                "cots_part": "M4_TITANIUM_BOLT",
                "cots_qty": 16,
                "quality_tier": "ASIL-D",
            }
            res = engine.calculate_4layer_bom(payload)
            print(f"[+] Total BOM Cost: ${res['total_bom_cost_usd']} USD")
            print(f"[+] Microsecond Latency: {res['calculation_latency_us']} us")
        elif choice == "2":
            payload = {
                "order_id": "ORD-HARNESS-SAT-002",
                "material": "CARBON_FIBER",
                "material_qty": 1.2,
                "machining_operation": "LASER_CUTTING",
                "machining_hours": 1.0,
                "cots_part": "DEUTSCH_DT04",
                "cots_qty": 8,
                "quality_tier": "ASIL-D",
            }
            res = engine.calculate_4layer_bom(payload)
            print(f"[+] Satellite Harness BOM: ${res['total_bom_cost_usd']} USD")
        elif choice == "3":
            quote = {
                "order_id": "ORD-AUTO-SETTLE-003",
                "total_bom_cost_usd": 285.50,
            }
            rec = engine.execute_contract_settlement(
                quote, "CLIENT-BOT-ALPHA-7", "0xTOKEN_ESCROW_HASH_99"
            )
            print(f"[+] Contract Sealed: {rec['contract_id']}")
            print(f"[+] WORM Receipt: {rec['worm_contract_receipt']}")
        elif choice == "4":
            print("[*] Executing 2-Pass ZDR Wipe...")
            buf = bytearray(b"COMMERCE_PAYLOAD_BUFFER" * 100)
            receipt = engine.execute_2pass_zdr(buf)
            print(f"[+] ZDR Complete: Residual={receipt['residual_mb']}MB")
            print(f"[+] WORM Receipt: {receipt['worm_receipt']}")
        elif choice == "5":
            print("[*] Initiating Full Autonomous Commerce Cycle...")
            payload = {
                "order_id": "ORD-E2E-AUTONOMOUS-004",
                "material": "TC4_TITANIUM",
                "material_qty": 2.0,
                "machining_operation": "5_AXIS_CNC",
                "machining_hours": 4.0,
                "cots_part": "M4_TITANIUM_BOLT",
                "cots_qty": 24,
                "quality_tier": "ASIL-D",
            }
            quote = engine.calculate_4layer_bom(payload)
            contract = engine.execute_contract_settlement(
                quote, "SWARM-AGENT-OMEGA", "0xESCROW_PROOF_55"
            )
            buf = bytearray(b"E2E_CONTRACT_SCRATCH" * 150)
            zdr = engine.execute_2pass_zdr(buf)
            print(f"[+] Cycle Sealed! Total=${quote['total_bom_cost_usd']}")
            print(f"[+] Contract ID={contract['contract_id']}")
            print(f"[+] ZDR Receipt={zdr['worm_receipt']}")
        else:
            print("[-] Invalid option. Please select 0-5.")


if __name__ == "__main__":
    main()
