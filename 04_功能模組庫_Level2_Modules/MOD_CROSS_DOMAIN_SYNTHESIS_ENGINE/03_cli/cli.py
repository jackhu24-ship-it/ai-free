# -*- coding: utf-8 -*-
"""
🔱 PHANToM Grid :: Level 4 Sovereign Master CLI Console — Agentic Synthesizer
=============================================================================
Provides zero-memory-burden 1-N interactive menu, --json machine receipts,
and full lifecycle autonomous execution with 50GB VRAM & 2-Pass ZDR safety.
"""
import argparse
import json
import os
import sys
import time
from pathlib import Path

# Add double track directory to sys.path
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR / "02_double_track_code"))

from module_agentic_synthesizer import AgenticSynthesizerEngine
from runner import SovereignSynthesizerRunner

# ANSI TrueColor Escape Sequences
C_CYAN = "\033[38;2;0;240;255m"
C_MAGENTA = "\033[38;2;255;0;60m"
C_AMBER = "\033[38;2;255;184;0m"
C_GREEN = "\033[38;2;0;255;163m"
C_DIM = "\033[38;2;139;148;158m"
C_BOLD = "\033[1m"
C_RESET = "\033[0m"


def print_banner():
    banner = f"""{C_CYAN}{C_BOLD}
========================================================================================
🔱 PHANToM Grid :: World-Class Sovereign Agentic Synthesizer (MOD_AGENTIC_SYNTHESIZER)
   [Pillar 1: NotebookLM] x [Pillar 2: Napkin AI] x [Pillar 3: Lovable + Cursor]
========================================================================================{C_RESET}
  {C_DIM}ASIL-D Deterministic Execution | 50GB VRAM Ceiling | 2-Pass ZDR (0.00MB Residue){C_RESET}
"""
    print(banner)


def run_interactive_menu():
    runner = SovereignSynthesizerRunner()
    engine = runner.engine

    while True:
        print_banner()
        print(f"  {C_BOLD}[1]{C_RESET} Execute Full 3-Pillar Autonomous Pipeline (End-to-End)")
        print(f"  {C_BOLD}[2]{C_RESET} Pillar 1: Knowledge Ingestion & Podcast Script (NotebookLM)")
        print(f"  {C_BOLD}[3]{C_RESET} Pillar 2: Automated Visual Architecture Synthesis (Napkin AI)")
        print(f"  {C_BOLD}[4]{C_RESET} Pillar 3: Dual-Track UI & Backend Generation (Lovable + Cursor)")
        print(f"  {C_BOLD}[5]{C_RESET} View World-Class Specification Schema (YAML)")
        print(f"  {C_BOLD}[6]{C_RESET} Trigger Emergency 2-Pass ZDR Wipe (0xAA -> 0x00)")
        print(f"  {C_BOLD}[Q]{C_RESET} Exit Sovereign Console\n")

        choice = input(f"Select option [1-6, Q]: ").strip().upper()
        if choice == "1":
            print(f"\n{C_AMBER}>>> Executing Full 3-Pillar Synthesis Pipeline...{C_RESET}")
            res = runner.run_full_pipeline()
            print(f"{C_GREEN}SUCCESS: Pipeline Completed in {res.get('total_elapsed_sec', 0):.3f}s{C_RESET}")
            print(f"Receipt ID: {res['result_digest']['receipt_id']}")
            print(f"ZDR Status: {res['zdr_metrics']['status']} (Residue: {res['zdr_metrics']['residual_mb']} MB)")
            input(f"\nPress Enter to return to menu...")
        elif choice == "2":
            print(f"\n{C_AMBER}>>> Ingesting Specs & Synthesizing Podcast Script...{C_RESET}")
            ingest = engine.execute_pillar_1_ingestion()
            print(f"{C_GREEN}Whitepaper Length: {len(ingest.whitepaper_markdown)} chars | Confidence: {ingest.confidence_score:.3f}{C_RESET}")
            print(f"{C_CYAN}Podcast Host Dialogue Sample:{C_RESET}")
            for d in ingest.podcast_script["dialogues"][:2]:
                print(f"  [{d['speaker']}]: {d['text']}")
            input(f"\nPress Enter to return to menu...")
        elif choice == "3":
            print(f"\n{C_AMBER}>>> Synthesizing Visual Architecture (Napkin AI)...{C_RESET}")
            ingest = engine.execute_pillar_1_ingestion()
            visual = engine.execute_pillar_2_visual_synthesis(ingest)
            print(f"{C_GREEN}Title Safe: {visual.title_safe_ratio*100:.1f}% | Action Safe: {visual.action_safe_ratio*100:.1f}%{C_RESET}")
            print(f"Color Palette Accent: {visual.cyberpunk_palette['cyan_accent']}")
            input(f"\nPress Enter to return to menu...")
        elif choice == "4":
            print(f"\n{C_AMBER}>>> Forking Lovable UI & Cursor Backend Tracks...{C_RESET}")
            ingest = engine.execute_pillar_1_ingestion()
            visual = engine.execute_pillar_2_visual_synthesis(ingest)
            dual = engine.execute_pillar_3_dual_track(visual)
            print(f"{C_GREEN}Frontend Components Generated: {len(dual.frontend_components)}{C_RESET}")
            print(f"{C_GREEN}Backend Modules Synthesized: {len(dual.backend_modules)}{C_RESET}")
            print(f"Sandbox Validation Passed: {dual.sandbox_validation_passed}")
            input(f"\nPress Enter to return to menu...")
        elif choice == "5":
            print(f"\n{C_AMBER}>>> World-Class Specification Schema:{C_RESET}")
            print(json.dumps(engine.config, indent=2))
            input(f"\nPress Enter to return to menu...")
        elif choice == "6":
            print(f"\n{C_AMBER}>>> Executing Emergency 2-Pass ZDR Memory Purge...{C_RESET}")
            zdr = engine.execute_zdr_sanitization()
            print(f"{C_GREEN}ZDR Complete: {zdr['residual_mb']} MB residue remaining.{C_RESET}")
            input(f"\nPress Enter to return to menu...")
        elif choice in ("Q", "QUIT", "EXIT"):
            print(f"{C_CYAN}Exiting console. Goodbye!{C_RESET}")
            break


def main():
    parser = argparse.ArgumentParser(description="World-Class Sovereign Agentic Synthesizer CLI")
    parser.add_argument("--json", action="store_true", help="Output machine-readable JSON receipt")
    parser.add_argument("--pipeline", action="store_true", help="Run full 3-pillar pipeline and exit")
    parser.add_argument("--ingest", action="store_true", help="Run Pillar 1 Ingestion and exit")
    parser.add_argument("--visualize", action="store_true", help="Run Pillar 2 Visual Synthesis and exit")
    parser.add_argument("--dual-track", action="store_true", help="Run Pillar 3 Dual-Track Dev and exit")
    parser.add_argument("--zdr", action="store_true", help="Run 2-Pass ZDR Purge and exit")
    parser.add_argument("--input", type=str, default=None, help="Custom input engineering spec text")

    args = parser.parse_args()

    runner = SovereignSynthesizerRunner()
    engine = runner.engine

    if args.json:
        if args.ingest:
            out = engine.execute_pillar_1_ingestion(args.input)
            print(out.model_dump_json())
        elif args.visualize:
            ing = engine.execute_pillar_1_ingestion(args.input)
            vis = engine.execute_pillar_2_visual_synthesis(ing)
            print(vis.model_dump_json())
        elif args.dual_track:
            ing = engine.execute_pillar_1_ingestion(args.input)
            vis = engine.execute_pillar_2_visual_synthesis(ing)
            dt = engine.execute_pillar_3_dual_track(vis)
            print(dt.model_dump_json())
        elif args.zdr:
            res = engine.execute_zdr_sanitization()
            print(json.dumps(res))
        else:
            res = runner.run_full_pipeline(args.input)
            print(json.dumps(res))
        return

    if args.pipeline:
        print_banner()
        res = runner.run_full_pipeline(args.input)
        print(f"{C_GREEN}Pipeline Execution Finished. Status: {res.get('status')}{C_RESET}")
        return

    # Default to interactive menu
    run_interactive_menu()


if __name__ == "__main__":
    main()
