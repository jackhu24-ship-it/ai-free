# -*- coding: utf-8 -*-
"""
PHANToM Grid :: Cognitive Evolution Module (Room 1)
rStar Dual-Model Evaluator (Generator ✕ Discriminator Mutual Reasoning)
Author: Office 1 Sapper & Little Xiaomi
Supervisor: Acting Commander Xiaomi
Reference: Microsoft Research rStar (NeurIPS 2024 / 2025)
Invariant: ZDR 0.00MB, Non-parametric Pure Metric Evaluation
"""

from typing import List, Dict, Any, Tuple
import re

class RStarDualEvaluator:
    """
    rStar 雙模型互檢打分器：
    拆分為 Generator 提案生成與 Discriminator 邏輯審查。
    免除大模型蒸餾，純以雙向互檢與微動作集評估中間思維步驟。
    """
    
    MICRO_ACTIONS = [
        "decompose_subtask",
        "propose_hypothesis",
        "sandbox_dry_run",
        "verify_syntax_ast",
        "backtrack_prune"
    ]
    
    def __init__(self, confidence_threshold: float = 0.75):
        self.confidence_threshold = confidence_threshold
        
    def evaluate_step(self, step_action: str, reasoning_chain: str, context: Dict[str, Any]) -> Tuple[bool, float, str]:
        """
        Discriminator 審核 Generator 提出的單步推理
        返回: (是否放行, 步級信任度分數, 評判日誌)
        """
        score = 1.0
        reasons = []
        
        # 1. 檢驗微動作合法性
        if not any(act in step_action for act in self.MICRO_ACTIONS):
            score -= 0.3
            reasons.append("Unrecognized micro-action")
            
        # 2. 檢驗口頭自檢幻覺 (Anti-Sycophancy)
        sycophancy_markers = ["trust me", "obviously", "definitely correct", "無需測試", "肯定是這樣"]
        for marker in sycophancy_markers:
            if marker in reasoning_chain:
                score -= 0.4
                reasons.append(f"Sycophancy marker detected: '{marker}'")
                
        # 3. 檢驗長度與幾何邊界
        if len(reasoning_chain) > 4000:
            score -= 0.2
            reasons.append("Excessive reasoning length, potential hallucination loop")
            
        passed = score >= self.confidence_threshold
        log = "PASSED" if passed else f"PRUNED: {', '.join(reasons)}"
        return passed, max(0.0, score), log

    def mutual_verify(self, candidate_branches: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        在多個候選思維分支中進行組內互檢，挑選最高可信度分支 (Best-of-N Search)
        """
        best_branch = None
        best_score = -1.0
        
        for branch in candidate_branches:
            action = branch.get("action", "")
            chain = branch.get("chain", "")
            ctx = branch.get("context", {})
            passed, score, log = self.evaluate_step(action, chain, ctx)
            branch["verified"] = passed
            branch["score"] = score
            branch["audit_log"] = log
            
            if passed and score > best_score:
                best_score = score
                best_branch = branch
                
        return best_branch or (candidate_branches[0] if candidate_branches else {})
