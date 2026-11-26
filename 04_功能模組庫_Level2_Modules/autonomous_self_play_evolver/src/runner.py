#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Track A :: AutonomousSelfPlayRunner (PG-MOD-29-SELF-EVOLVE)
Rule 83 Compliant Dynamic MODULE_ROOT Orchestrator.
"""
import sys
from pathlib import Path
from typing import Dict, Any, List

MODULE_ROOT = Path(__file__).resolve().parent.parent
if str(MODULE_ROOT) not in sys.path:
    sys.path.insert(0, str(MODULE_ROOT))

from src.engine.self_play_evolver_engine import SelfPlayEvolverEngine


class AutonomousSelfPlayRunner:
    """Top-level Sovereign Orchestrator for PG-MOD-29-SELF-EVOLVE."""

    def __init__(self, seed: int = 42) -> None:
        self.module_root = MODULE_ROOT
        self.module_id = "PG-MOD-29-SELF-EVOLVE"
        self.engine = SelfPlayEvolverEngine(seed=seed)

    def run_evolution_session(
        self,
        rounds: int = 8,
        rollouts_per_round: int = 8,
        vram_gb: float = 6.5,
    ) -> Dict[str, Any]:
        """Runs a complete Left/Right Brain Self-Play + RLVR Verifier evolution loop with ZDR cleanup."""
        self.engine.check_vram_guard(vram_gb)
        history: List[Dict[str, Any]] = []
        initial_skill = round(float(self.engine.skill_vector.mean()), 4)

        try:
            for r in range(1, rounds + 1):
                difficulty = 1.0 + 0.12 * (r - 1)
                task = self.engine.propose_synthetic_task(round_idx=r, difficulty=difficulty)
                candidates = self.engine.rollout_solver_candidates(task, num_rollouts=rollouts_per_round)
                ver = self.engine.verify_in_sandbox(task, candidates)
                step_info = self.engine.apply_grpo_evolution_step(task, ver, proposed_drift_ratio=1.12)
                history.append(step_info)

            final_skill = history[-1]["skill_level"] if history else initial_skill
            latency_us = self.engine.kernel.benchmark_latency_us(loops=200)
            solidified_count = len(self.engine.solidified_rules)
        finally:
            zdr_receipt = self.engine.zdr_double_wipe()

        return {
            "status": "PASS",
            "module_id": self.module_id,
            "rounds_completed": rounds,
            "rollouts_per_round": rollouts_per_round,
            "initial_skill_level": initial_skill,
            "final_skill_level": final_skill,
            "skill_improvement_delta": round(final_skill - initial_skill, 4),
            "solidified_rules_count": solidified_count,
            "sram_kernel_latency_us": latency_us,
            "zdr_receipt": zdr_receipt,
            "history": history,
        }


if __name__ == "__main__":
    runner = AutonomousSelfPlayRunner()
    res = runner.run_evolution_session(rounds=6, rollouts_per_round=8)
    print(
        f"[RUNNER PASS] {res['module_id']} | Skill {res['initial_skill_level']} -> {res['final_skill_level']} "
        f"| Latency={res['sram_kernel_latency_us']}us | ZDR={res['zdr_receipt']['residual_mb']}MB"
    )
