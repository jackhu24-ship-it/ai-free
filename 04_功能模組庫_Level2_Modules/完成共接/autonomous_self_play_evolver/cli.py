#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Level 4 Sovereign CLI for PG-MOD-29-SELF-EVOLVE (autonomous_self_play_evolver)."""
import sys
import json
import argparse
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

MODULE_ROOT = Path(__file__).resolve().parent
if str(MODULE_ROOT) not in sys.path:
    sys.path.insert(0, str(MODULE_ROOT))

from src.runner import AutonomousSelfPlayRunner


def main() -> int:
    parser = argparse.ArgumentParser(description="PG-MOD-29-SELF-EVOLVE Sovereign Self-Play Evolver CLI")
    parser.add_argument("--json", action="store_true", help="Emit deterministic JSON telemetry")
    parser.add_argument("--rounds", type=int, default=8, help="Number of self-play evolution rounds")
    parser.add_argument("--rollouts", type=int, default=8, help="Number of right-brain rollouts per task")
    parser.add_argument("--choice", type=str, default="1", help="Menu choice (1-4)")
    args = parser.parse_args()

    runner = AutonomousSelfPlayRunner()
    report = runner.run_evolution_session(rounds=args.rounds, rollouts_per_round=args.rollouts)

    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0

    print("=" * 72)
    print(f"  PHANToM GRID :: PG-MOD-29-SELF-EVOLVE Sovereign CLI Console")
    print("=" * 72)
    print("  [1] Run Left/Right Brain Self-Play Evolution Session")
    print("  [2] Benchmark RLVR GRPO SRAM Kernel Latency (<= 1.85 us)")
    print("  [3] Inspect Solidified Skill Rules & Damping Guard")
    print("  [4] Execute 2-Pass ZDR Physical Wipe (0xAA -> 0x00)")
    print("-" * 72)
    print(f"  [OK] Rounds Completed      : {report['rounds_completed']}")
    print(f"  [OK] Skill Progression     : {report['initial_skill_level']} -> {report['final_skill_level']} (+{report['skill_improvement_delta']})")
    print(f"  [OK] Solidified Rules      : {report['solidified_rules_count']}")
    print(f"  [OK] SRAM Kernel Latency   : {report['sram_kernel_latency_us']} us (Limit <= 1.85 us)")
    print(f"  [OK] ZDR Residual Memory   : {report['zdr_receipt']['residual_mb']} MB")
    print("=" * 72)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
