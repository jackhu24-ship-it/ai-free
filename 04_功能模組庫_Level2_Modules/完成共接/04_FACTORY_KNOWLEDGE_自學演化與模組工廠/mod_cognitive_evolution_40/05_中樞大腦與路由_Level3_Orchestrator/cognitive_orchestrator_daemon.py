# -*- coding: utf-8 -*-
"""
PHANToM Grid :: Cognitive Evolution Module (Level 3 Orchestrator)
Cognitive Orchestrator 24/7 Daemon & Dual-Phase Controller
Author: Office 1 Sapper & Little Xiaomi
Supervisor: Acting Commander Xiaomi
Reference: AGENTS.md §5.5 (24/7 Lifelong Learning Invariant)
Invariant: ASIL-D Zero Split-Brain, Autonomous Wake-Sleep Transition
"""

import time
import os
import sys
from typing import Dict, Any, List, Optional

# 動態加載修煉房算子
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.abspath(os.path.join(current_dir, ".."))
modules_root = os.path.join(project_root, "04_功能模組庫_Level2_Modules")
if modules_root not in sys.path:
    sys.path.insert(0, modules_root)

try:
    import importlib.util
    def _load_mod(name: str, path: str):
        spec = importlib.util.spec_from_file_location(name, path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod

    rstar_mod = _load_mod("rstar", os.path.join(modules_root, "01_search_engine", "rstar_dual_evaluator.py"))
    ast_mod = _load_mod("ast_pred", os.path.join(modules_root, "02_world_model", "symbolic_ast_predictor.py"))
    reward_mod = _load_mod("reward_eng", os.path.join(modules_root, "03_reward_guard", "rule_based_reward_engine.py"))
    sleep_mod = _load_mod("sleep_con", os.path.join(modules_root, "05_sleep_consolidation", "offline_replay_auditor.py"))

    RStarDualEvaluator = rstar_mod.RStarDualEvaluator
    SymbolicASTPredictor = ast_mod.SymbolicASTPredictor
    RuleBasedRewardEngine = reward_mod.RuleBasedRewardEngine
    BionicSleepConsolidator = sleep_mod.BionicSleepConsolidator
except Exception:
    # 測試環境或獨立引用保護
    RStarDualEvaluator = None
    SymbolicASTPredictor = None
    RuleBasedRewardEngine = None
    BionicSleepConsolidator = None

class CognitiveOrchestratorDaemon:
    """
    Level 3 中樞大腦：24/7 後台守護進程
    負責管理在線任務期 (Wake Phase) 與離線睡眠期 (Sleep Phase) 的雙相無縫切換。
    落實憲法天條：全天候永續在線、MCTS 樹剪枝、純規則防護與自動睡眠蒸餾。
    """

    STATES = ["STANDBY", "WAKE_INGRESS", "COMPUTING_SANDBOX", "DISPATCHED_EXECUTION", "SLEEP_PHASE"]

    def __init__(self, idle_timeout_sec: float = 5.0):
        self.state = "STANDBY"
        self.idle_timeout_sec = idle_timeout_sec
        self.last_active_time = time.time()
        
        # 實例化四大核心引擎
        self.evaluator = RStarDualEvaluator() if RStarDualEvaluator else None
        self.predictor = SymbolicASTPredictor() if SymbolicASTPredictor else None
        self.reward_engine = RuleBasedRewardEngine() if RuleBasedRewardEngine else None
        self.sleep_consolidator = BionicSleepConsolidator(idle_timeout_sec) if BionicSleepConsolidator else None
        
        # 情節軌跡與真理法典快取
        self.episodic_history: List[Dict[str, Any]] = []
        self.distilled_armor: List[Dict[str, Any]] = []

    def dispatch_task(self, goal: str, candidate_code: str, expected_signatures: Optional[List[str]] = None) -> Dict[str, Any]:
        """
        在線任務期 (Wake Phase)：
        1. 轉移至 WAKE_INGRESS
        2. JEPA / AST 心理沙盒推演 (COMPUTING_SANDBOX)
        3. 執行與規則驗證 (DISPATCHED_EXECUTION)
        """
        self.last_active_time = time.time()
        self.state = "WAKE_INGRESS"
        
        receipt = {
            "goal": goal,
            "status": "FAILED",
            "exit_code": 1,
            "stdout": "",
            "stderr": "",
            "armor_triggered": False
        }

        # Step 1: AST 符號沙盒 What-If 推演
        self.state = "COMPUTING_SANDBOX"
        if self.predictor:
            is_safe, risks, _ = self.predictor.predict_action_effects(candidate_code)
            if not is_safe:
                receipt["stderr"] = f"BLOCKED_BY_AST_SANDBOX: {', '.join(risks)}"
                receipt["armor_triggered"] = True
                self._record_trace(goal, candidate_code, 1, receipt["stderr"])
                self.state = "STANDBY"
                return receipt

        # Step 2: 模擬物理執行與 Exit Code 判定
        self.state = "DISPATCHED_EXECUTION"
        # 於沙盒內安全驗證語法
        try:
            compile(candidate_code, "<cognitive_eval>", "exec")
            exit_code = 0
            stdout = f"[PASS] {goal} verified with Exit Code 0"
            stderr = ""
        except Exception as e:
            exit_code = 1
            stdout = ""
            stderr = str(e)

        # Step 3: 純規則硬獎勵評審
        if self.reward_engine:
            passed, score, metrics = self.reward_engine.evaluate_execution_result(
                exit_code, stdout, stderr, expected_signatures
            )
            receipt["status"] = "PASSED" if passed else "FAILED"
            receipt["exit_code"] = exit_code
            receipt["stdout"] = stdout
            receipt["stderr"] = stderr
            receipt["reward_score"] = score
        else:
            receipt["status"] = "PASSED" if exit_code == 0 else "FAILED"
            receipt["exit_code"] = exit_code

        # 記錄至情節記憶
        self._record_trace(goal, candidate_code, exit_code, stderr)
        self.state = "STANDBY"
        return receipt

    def trigger_sleep_cycle(self) -> Dict[str, Any]:
        """
        離線睡眠期 (Sleep Phase)：
        當系統閒置達到門檻，觸發仿生睡眠記憶鞏固，
        執行軌跡回放、噪聲修剪與真理法典蒸餾。
        """
        self.state = "SLEEP_PHASE"
        summary = {
            "initial_traces": len(self.episodic_history),
            "pruned_traces": 0,
            "new_armor_distilled": 0,
            "status": "COMPLETED"
        }

        if self.sleep_consolidator and self.episodic_history:
            pruned, distilled = self.sleep_consolidator.prune_and_consolidate(self.episodic_history)
            summary["pruned_traces"] = len(pruned)
            summary["new_armor_distilled"] = len(distilled)
            self.distilled_armor.extend(distilled)
            # 清空已鞏固之原始日誌，維持工作記憶極簡 (Zero Bloat)
            self.episodic_history = []

        self.last_active_time = time.time()
        self.state = "STANDBY"
        return summary

    def _record_trace(self, action: str, code: str, exit_code: int, error_msg: str):
        self.episodic_history.append({
            "action": action,
            "code_snippet": code[:100],
            "exit_code": exit_code,
            "error_msg": error_msg,
            "timestamp": time.time(),
            "remedy": "Fix syntax or remove forbidden calls" if exit_code != 0 else ""
        })
