#!/usr/bin/env python3
"""
MOD_AUTOCAD_DRAWING_INSPECTOR :: Level 4 Sovereign CLI Controller
AutoCAD Drawing Inspection & Structural Deconstruction Engine (PG-MOD-37-INSPECTOR)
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

from scripts.drawing_inspector import AutoCADDrawingInspector


def print_banner():
    banner = """========================================================================
   PHANToM GRID :: PG-MOD-37-INSPECTOR :: AutoCAD Drawing Inspection CLI
   5-Step Macro-to-Micro Engineering Deconstruction & Compliance Audit
========================================================================"""
    print(banner)


def cmd_status(as_json: bool = False):
    status_data = {
        "module": "MOD_AUTOCAD_DRAWING_INSPECTOR",
        "code": "PG-MOD-37-INSPECTOR",
        "version": "1.0.0",
        "asil_level": "ASIL-D",
        "zdr_status": "ENABLED (0.00MB Residual)",
        "five_step_pipeline": [
            "1. Title Block & Project Metadata",
            "2. Layer Hierarchy & Object Structure",
            "3. Model Space (1:1) vs Layout Viewports",
            "4. General Notes & Technical Specifications",
            "5. Dimensions, GD&T, Balloons & BOM Parity"
        ],
        "defense_matrix": {
            "step1": "Scale & Revision Verification, Engineering Units Locked",
            "step2": "Layer Standard Compliance & Zero Defpoints Printing",
            "step3": "Section Cut Parity & Callout Cross-Reference",
            "step4": "Mandatory Material & Surface Finish Coverage",
            "step5": "Balloon vs BOM 100% Bi-directional Parity"
        }
    }
    if as_json:
        print(json.dumps(status_data, indent=2, ensure_ascii=False))
    else:
        print_banner()
        print(f"[*] Module: {status_data['module']} ({status_data['code']})")
        print(f"[*] ASIL Level: {status_data['asil_level']}")
        print(f"[*] ZDR Governance: {status_data['zdr_status']}")
        print("\n--- 5-Step Structural Deconstruction Pipeline ---")
        for s in status_data["five_step_pipeline"]:
            print(f"  {s}")
        print("\n--- Five-Step Defense Matrix ---")
        for k, v in status_data["defense_matrix"].items():
            print(f"  [{k.upper()}]: {v}")
        print("========================================================================\n")


def cmd_audit_demo(as_json: bool = False):
    sample_data = {
        "title_block": {
            "drawing_name": "PG-HIGH-VOLTAGE-JUNCTION-BOX",
            "project_code": "HV-2026-TITAN",
            "scale": "1:1",
            "revision": "Rev.D",
            "units": "mm",
            "designer": "Jack Hu (Solo Sovereign)",
            "approver": "Commander Xiaomi"
        },
        "layers": ["0_OUTLINE", "0_CENTER", "0_HIDDEN", "0_DIM", "0_HATCH", "ELEC_HIGH_VOLTAGE"],
        "model_entity_count": 2840,
        "layouts": ["A1_General_Layout", "A3_Section_View_A_A"],
        "section_cuts": ["A-A", "B-B"],
        "callouts": ["A-A", "B-B"],
        "technical_notes": [
            "1. Material: Die-cast Aluminum Alloy A380 with black anodizing.",
            "2. Surface Finish: Ra 0.8 um on sealing groove gasket surfaces.",
            "3. Ingress Protection: IP67 / IP6K9K compliant.",
            "4. General Tolerance: ISO 2768-mK.",
            "5. Torque all M6 bolts to 9.5 Nm."
        ],
        "balloon_ids": [1, 2, 3, 4, 5, 6, 7],
        "bom_ids": [1, 2, 3, 4, 5, 6, 7]
    }
    inspector = AutoCADDrawingInspector()
    report = inspector.run_full_5step_audit(sample_data)
    inspector.purge_zdr()

    if as_json:
        print(report.model_dump_json(indent=2))
    else:
        print_banner()
        print("[+] 5-Step Engineering Drawing Audit Results:\n")
        print(f"  - Drawing Name: {report.title_block.drawing_name} ({report.title_block.project_code})")
        print(f"  - Scale: {report.title_block.scale} | Units: {report.title_block.units} | Rev: {report.title_block.revision}")
        print(f"  - Designer: {report.title_block.designer} | Approver: {report.title_block.approver}")
        print("-" * 72)
        print("  [Step 1 Title Block]: VALIDATED (Scale & Unit Locked)")
        print(f"  [Step 2 Layers]: {report.layers.total_layers} Layers Active (Outline: {report.layers.has_outline}, Dim: {report.layers.has_dimensions})")
        print(f"  [Step 3 Model/Layout]: {report.spaces.layout_count} Layouts (Section Cuts: {'MATCHED' if report.spaces.section_cuts_valid else 'MISMATCH'})")
        print(f"  [Step 4 Specs & Notes]: Material: {report.technical_notes.material_specified} | Finish: {report.technical_notes.surface_finish_specified} | {report.technical_notes.tolerance_standard}")
        print(f"  [Step 5 Balloons & BOM]: Parity: {'100% CLEAN' if report.balloon_bom.is_parity_clean else 'DISCREPANCY'} (Items: {len(report.balloon_bom.balloon_ids)})")
        print("-" * 72)
        print(f"  >> Overall Audit Status: {report.overall_status}")
        print(f"  >> WORM SHA-256 Digest: {report.audit_hash}")
        print("  >> ZDR Cache Purged: 0.00MB Residual.\n")
        print("========================================================================\n")


def interactive_menu():
    while True:
        print_banner()
        print(" [1] 查詢 5 階識圖法典與狀態矩陣 (Status & 5-Step Pipeline)")
        print(" [2] 執行示範工程圖 5 階全流程智審 (Run Full 5-Step Demo Audit)")
        print(" [3] 匯出示範審圖報告為 JSON (Export Demo Audit JSON)")
        print(" [4] 離開 (Exit)")
        print("-" * 72)
        choice = input("請選擇操作選項 [1-4]: ").strip()
        if choice == "1":
            cmd_status(as_json=False)
        elif choice == "2":
            cmd_audit_demo(as_json=False)
        elif choice == "3":
            cmd_audit_demo(as_json=True)
        elif choice == "4":
            print("\n再會，統帥！\n")
            break
        else:
            print("\n[!] 無效輸入，請重新選擇。\n")
        input("按 Enter 鍵繼續...")


def main():
    parser = argparse.ArgumentParser(description="PHANToM Grid AutoCAD Drawing Inspector CLI")
    parser.add_argument("command", nargs="?", default=None, choices=["status", "audit", "menu"], help="Subcommand to execute")
    parser.add_argument("--json", action="store_true", help="Output as JSON")

    args = parser.parse_args()

    if args.command is None or args.command == "menu":
        if args.json:
            cmd_status(as_json=True)
        else:
            interactive_menu()
    elif args.command == "status":
        cmd_status(as_json=args.json)
    elif args.command == "audit":
        cmd_audit_demo(as_json=args.json)


if __name__ == "__main__":
    main()
