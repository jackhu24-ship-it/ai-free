"""
Unit Tests for AI Self-Learning 1.0, 2.0, 3.0 Modules
Covers:
- ThoughtMCTSScheduler (1.0)
- DPOExperienceFlywheel (1.0)
- LatentWorldModelPredictor (2.0)
- TaskArithmeticMerger (3.0)
"""

import pytest
import numpy as np
from src.evolution.room_v1_sandbox.thought_mcts_scheduler import ThoughtMCTSScheduler, ThoughtNode
from src.evolution.room_v1_sandbox.dpo_experience_flywheel import DPOExperienceFlywheel
from src.evolution.room_v2_world_model.latent_world_model import LatentWorldModelPredictor
from src.evolution.room_v3_collective.task_arithmetic_merger import TaskArithmeticMerger

def test_thought_mcts_scheduler_1_0():
    scheduler = ThoughtMCTSScheduler(prune_threshold=0.3)
    root = ThoughtNode(thought_text="Problem: solve x + 2 = 5", score=1.0)

    # Mock candidate step evaluation
    candidates = ["Step 1: subtract 2 -> x = 3", "Step 1: add 2 -> x = 7 (error)"]
    def verifier(text: str) -> float:
        return 0.9 if "subtract" in text else 0.1

    children = scheduler.expand(root, candidates, verifier)
    assert len(children) == 2

    # Verify best candidate selection via UCB1
    best = scheduler.select_best_candidate(root)
    assert "subtract" in best.thought_text

    # Verify pruning and backtracking on error branch
    error_node = children[1]
    backtracked = scheduler.prune_and_backtrack(error_node)
    assert backtracked == root
    assert len(root.children) == 1

def test_dpo_experience_flywheel_1_0():
    flywheel = DPOExperienceFlywheel()
    pair = flywheel.record_experience(
        task_id="TASK-001",
        prompt="Fix division by zero",
        rejected_code="def f(x): return 1/x",
        chosen_code="def f(x): return 1/x if x != 0 else 0",
        error_diagnostic="ZeroDivisionError"
    )

    assert "sha256" in pair
    assert len(pair["sha256"]) == 64
    dataset = flywheel.export_dataset()
    assert len(dataset) == 1

    # ZDR clean
    res = flywheel.zdr_clean()
    assert res == 0.0

def test_latent_world_model_2_0():
    np.random.seed(42)
    model = LatentWorldModelPredictor(latent_dim=16)
    init_latent = np.random.randn(16).tolist()
    actions = [np.random.randn(16).tolist() for _ in range(3)]

    # Rollout in mental latent space
    rollout = model.imagine_rollout(init_latent, actions)
    assert rollout["steps"] == 3
    assert isinstance(rollout["accumulated_value"], float)

    # Counterfactual What-If comparison
    action_a = np.random.randn(16).tolist()
    action_b = np.random.randn(16).tolist()
    cf = model.counterfactual_eval(init_latent, action_a, action_b)
    assert cf["chosen_branch"] in ["A", "B"]

    # Phase 4 ZDR scrub
    sample = [1.0, 2.0, 3.0]
    res = model.zdr_scrub_tensor(sample)
    assert res == 0.0
    assert sample == [0.0, 0.0, 0.0]

def test_task_arithmetic_merger_3_0():
    merger = TaskArithmeticMerger(adversary_tolerance=0.20, norm_threshold=4.0)
    base = [0.0] * 10

    # Legitimate task vectors from 2 agents
    tau_1 = [0.5] * 10   # norm ~= 1.58 <= 4.0
    tau_2 = [0.8] * 10   # norm ~= 2.53 <= 4.0
    # Adversarial poisoned vector from malicious agent
    tau_adv = [5.0] * 10 # norm ~= 15.8 > 4.0

    agents = [
        ("Agent_Geometry", tau_1),
        ("Agent_Optics", tau_2),
        ("Agent_Poisoner", tau_adv)
    ]

    result = merger.merge(base, agents, scaling_factor=0.5)
    # The poisoner should be filtered out
    assert result["accepted_count"] == 2
    assert result["rejected_count"] == 1
    assert "Agent_Poisoner" in merger.rejected_agents
    assert len(result["merged_weights"]) == 10
