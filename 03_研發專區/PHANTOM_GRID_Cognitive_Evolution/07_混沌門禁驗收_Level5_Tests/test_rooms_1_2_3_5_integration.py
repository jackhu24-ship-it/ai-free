# -*- coding: utf-8 -*-
"""
PHANToM Grid :: Cognitive Evolution Module (Tests)
Level 5 Comprehensive Integration Test Suite (Rooms 1, 2, 3, 5)
Author: Office 1 Sapper & Little Xiaomi
Supervisor: Acting Commander Xiaomi
Invariant: ZDR 0.00MB, All Invariants Asserted, 100% Pass
"""

import sys
import os
import importlib.util

current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.abspath(os.path.join(current_dir, ".."))
modules_root = os.path.join(project_root, "04_功能模組庫_Level2_Modules")

def load_module_from_path(module_name: str, file_path: str):
    spec = importlib.util.spec_from_file_location(module_name, file_path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = mod
    spec.loader.exec_module(mod)
    return mod

# 動態加載各修煉房算子
rstar_mod = load_module_from_path(
    "rstar_dual_evaluator", 
    os.path.join(modules_root, "01_search_engine", "rstar_dual_evaluator.py")
)
ast_mod = load_module_from_path(
    "symbolic_ast_predictor", 
    os.path.join(modules_root, "02_world_model", "symbolic_ast_predictor.py")
)
reward_mod = load_module_from_path(
    "rule_based_reward_engine", 
    os.path.join(modules_root, "03_reward_guard", "rule_based_reward_engine.py")
)
sleep_mod = load_module_from_path(
    "offline_replay_auditor", 
    os.path.join(modules_root, "05_sleep_consolidation", "offline_replay_auditor.py")
)

RStarDualEvaluator = rstar_mod.RStarDualEvaluator
SymbolicASTPredictor = ast_mod.SymbolicASTPredictor
RuleBasedRewardEngine = reward_mod.RuleBasedRewardEngine
BionicSleepConsolidator = sleep_mod.BionicSleepConsolidator

def test_room1_rstar_dual_evaluator():
    evaluator = RStarDualEvaluator(confidence_threshold=0.7)
    branches = [
        {
            "action": "decompose_subtask",
            "chain": "Breaking the task into AST validation and MCTS branch exploration.",
            "context": {}
        },
        {
            "action": "random_guess",
            "chain": "trust me this will definitely correct without testing",
            "context": {}
        }
    ]
    best = evaluator.mutual_verify(branches)
    assert best["verified"] is True
    assert best["action"] == "decompose_subtask"
    assert "Unrecognized micro-action" in branches[1]["audit_log"]

def test_room2_symbolic_ast_predictor():
    predictor = SymbolicASTPredictor()
    
    # 安全代碼測試
    safe_code = """
def compute_sum(a: int, b: int) -> int:
    import math
    return a + b
"""
    is_safe, risks, features = predictor.predict_action_effects(safe_code)
    assert is_safe is True
    assert len(risks) == 0
    assert "compute_sum" in features["functions_defined"]
    
    # 破壞性代碼測試 (應被即時攔截)
    toxic_code = """
import os
os.system("rm -rf /")
"""
    is_safe_toxic, risks_toxic, _ = predictor.predict_action_effects(toxic_code)
    assert is_safe_toxic is False
    assert any("os.system" in r for r in risks_toxic)

def test_room3_rule_based_reward_and_grpo():
    engine = RuleBasedRewardEngine()
    
    # Exit Code 0 且包含預期簽名
    passed, score, metrics = engine.evaluate_execution_result(
        exit_code=0,
        stdout="[PASS] Task completed successfully with signature HASH_OK",
        stderr="",
        expected_signatures=["HASH_OK"]
    )
    assert passed is True
    assert score == 1.0
    assert metrics["exit_code_zero"] is True
    
    # GRPO 優勢值計算
    rewards = [1.0, 0.5, 0.0]
    advantages = engine.compute_grpo_advantages(rewards)
    assert len(advantages) == 3
    assert advantages[0] > advantages[1] > advantages[2]

def test_room5_bionic_sleep_consolidation():
    consolidator = BionicSleepConsolidator(idle_timeout_sec=0.1)
    traces = [
        {"action": "ping_status", "exit_code": 0, "error_msg": "", "remedy": ""},
        {
            "action": "compile_rust_kernel", 
            "exit_code": 1, 
            "error_msg": "Missing linkage to libc", 
            "remedy": "Add extern 'C' block and libc dependency"
        }
    ]
    
    pruned, distilled = consolidator.prune_and_consolidate(traces)
    assert len(pruned) == 2
    assert len(distilled) == 1
    assert "Missing linkage" in distilled[0]["fault_pattern"]
    assert distilled[0]["status"] == "IMMUNIZED"
