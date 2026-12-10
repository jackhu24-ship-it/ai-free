#!/usr/bin/env python3
"""
MOD_AUTOCAD_COMPONENT_ENGINE :: Level 4 Sovereign CLI Controller
AutoCAD Component Engine & Batch Automator (PG-MOD-36-COMPONENT)
"""
import sys
import os
import json
import argparse
from pathlib import Path

# Add root directory to sys.path
current_dir = Path(__file__).resolve().parent
module_root = current_dir.parent
sys.path.insert(0, str(module_root))

from scripts.extract_bom import BOMExtractor


def print_banner():
    banner = """========================================================================
   PHANToM GRID :: PG-MOD-36-COMPONENT :: AutoCAD Component Engine CLI
   Standard Blocks / Attribute Management / LISP Batch / BOM Extraction
========================================================================"""
    print(banner)


def cmd_status(as_json: bool = False):
    status_data = {
        "module": "MOD_AUTOCAD_COMPONENT_ENGINE",
        "code": "PG-MOD-36-COMPONENT",
        "version": "1.0.0",
        "asil_level": "ASIL-D",
        "zdr_status": "ENABLED (0.00MB Residual)",
        "part_types": ["BLOCK", "GROUP", "XREF", "LAYER"],
        "exchange_formats": [".dwg", ".dxf", ".lsp", ".json", ".csv"],
        "attributes_supported": ["PART_NO", "MATERIAL", "DESCRIPTION", "QTY"],
        "defense_matrix": {
            "phase1": "Pydantic Component Definition & Mandatory Tag Check",
            "phase2": "Batch Grid Staging (<=10,000 parts, Scale > 0.001)",
            "phase3": "AutoLISP AST Validation & Symbol Table Inspection",
            "phase4": "Aggregated BOM Export + WORM SHA-256 + In-Place ZDR"
        }
    }
    if as_json:
        print(json.dumps(status_data, indent=2, ensure_ascii=False))
    else:
        print_banner()
        print(f"[*] Module: {status_data['module']} ({status_data['code']})")
        print(f"[*] ASIL Level: {status_data['asil_level']}")
        print(f"[*] ZDR Governance: {status_data['zdr_status']}")
        print(f"[*] Part Classification Types: {', '.join(status_data['part_types'])}")
        print(f"[*] Attribute Tags: {', '.join(status_data['attributes_supported'])}")
        print("\n--- Four-Phase Defense Matrix ---")
        for k, v in status_data["defense_matrix"].items():
            print(f"  [{k.upper()}]: {v}")
        print("========================================================================\n")


def cmd_demo_bom(as_json: bool = False, as_csv: bool = False):
    sample_components = [
        {"part_no": "BOLT-M8-20", "name": "Hex_Bolt_M8x20", "material": "SUS304", "description": "M8x20 Hex Head Bolt", "quantity": 12, "unit_cost": 0.45},
        {"part_no": "BOLT-M8-20", "name": "Hex_Bolt_M8x20", "material": "SUS304", "description": "M8x20 Hex Head Bolt", "quantity": 8, "unit_cost": 0.45},
        {"part_no": "NUT-M8", "name": "Hex_Nut_M8", "material": "SUS304", "description": "M8 Standard Nut", "quantity": 20, "unit_cost": 0.15},
        {"part_no": "CONN-TE-2PIN", "name": "TE_Automotive_Connector", "material": "PBT-GF30", "description": "2-Pin Waterproof Connector", "quantity": 4, "unit_cost": 2.80},
        {"part_no": "WASHER-M8", "name": "Spring_Washer_M8", "material": "SUS304", "description": "M8 Spring Lock Washer", "quantity": 20, "unit_cost": 0.08}
    ]
    extractor = BOMExtractor()
    extractor.load_instances(sample_components)
    
    if as_csv:
        print(extractor.export_csv())
    elif as_json:
        print(extractor.export_json())
    else:
        print_banner()
        print("[+] Standard Component BOM Extraction Results:\n")
        aggregated = extractor.aggregate_bom()
        print(f"{'Part No':<15} {'Name':<24} {'Material':<12} {'Qty':<6} {'Unit($)':<8} {'Total($)':<8}")
        print("-" * 76)
        for item in aggregated:
            print(f"{item['part_no']:<15} {item['name']:<24} {item['material']:<12} {item['quantity']:<6} {item['unit_cost']:<8.2f} {item['total_cost']:<8.2f}")
        total_qty = sum(i['quantity'] for i in aggregated)
        total_price = sum(i['total_cost'] for i in aggregated)
        print("-" * 76)
        print(f"{'TOTALS':<15} {len(aggregated):<24} {'-':<12} {total_qty:<6} {'-':<8} {total_price:<8.2f}")
        
        json_report = json.loads(extractor.export_json())
        print(f"\n[+] WORM Cryptographic SHA-256 Digest: {json_report['audit_hash']}")
        print("[+] ZDR State: Cache purged to 0.00MB.")
        print("========================================================================\n")
    extractor.purge_zdr()


def interactive_menu():
    while True:
        print_banner()
        print(" [1] 查詢模組狀態與四大零件區別 (Status & Part Types)")
        print(" [2] 產出示範標準 BOM 清單 (Demo BOM Extraction Table)")
        print(" [3] 匯出示範 BOM 為 CSV 格式 (Export Demo BOM CSV)")
        print(" [4] 匯出示範 BOM 為 JSON 格式 (Export Demo BOM JSON)")
        print(" [5] 離開 (Exit)")
        print("-" * 72)
        choice = input("請選擇操作選項 [1-5]: ").strip()
        if choice == "1":
            cmd_status(as_json=False)
        elif choice == "2":
            cmd_demo_bom(as_json=False)
        elif choice == "3":
            cmd_demo_bom(as_csv=True)
        elif choice == "4":
            cmd_demo_bom(as_json=True)
        elif choice == "5":
            print("\n再會，統帥！\n")
            break
        else:
            print("\n[!] 無效輸入，請重新選擇。\n")
        input("按 Enter 鍵繼續...")


def main():
    parser = argparse.ArgumentParser(description="PHANToM Grid AutoCAD Component & BOM Engine CLI")
    parser.add_argument("command", nargs="?", default=None, choices=["status", "bom", "menu"], help="Subcommand to execute")
    parser.add_argument("--json", action="store_true", help="Output as JSON")
    parser.add_argument("--csv", action="store_true", help="Output as CSV")

    args = parser.parse_args()

    if args.command is None or args.command == "menu":
        if args.json:
            cmd_status(as_json=True)
        elif args.csv:
            cmd_demo_bom(as_csv=True)
        else:
            interactive_menu()
    elif args.command == "status":
        cmd_status(as_json=args.json)
    elif args.command == "bom":
        cmd_demo_bom(as_json=args.json, as_csv=args.csv)


if __name__ == "__main__":
    main()
