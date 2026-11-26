# -*- coding: utf-8 -*-
"""
PHANToM Grid :: Cognitive Evolution Module (Room 3)
Rule-Based Reward Engine & Anti-Reward Hacking Guard
Author: Office 1 Sapper & Little Xiaomi
Supervisor: Acting Commander Xiaomi
Reference: DeepSeek-R1 pure RL & GRPO (DeepSeek 2025)
Invariant: Objective Rule Assertions Only, Zero Neural Flattery
"""

from typing import Dict, Any, Tuple, List

class RuleBasedRewardEngine:
    """
    純規則硬獎勵引擎 (DeepSeek-R1 GRPO 原理)：
    徹底廢除神經網路獎勵模型 (RM)，杜絕 Reward Hacking 與長度偏差。
    以「Exit Code 0/1、語法檢查、物理斷言」作為客觀無偏真理信號。
    """
    
    def __init__(self):
        pass
        
    def evaluate_execution_result(self, exit_code: int, stdout: str, stderr: str, expected_signatures: List[str] = None) -> Tuple[bool, float, Dict[str, Any]]:
        """
        以客觀硬規則計算執行獎勵
        返回: (是否完全通過, 規則獎勵得分 [0.0 ~ 1.0], 詳細審計指標)
        """
        metrics = {
            "exit_code_zero": (exit_code == 0),
            "no_traceback": ("Traceback (most recent call last)" not in stderr),
            "signatures_matched": True,
            "deductions": []
        }
        
        # 1. Exit Code 物理硬指標 (權重 0.5)
        if exit_code != 0:
            metrics["deductions"].append(f"Non-zero exit code: {exit_code}")
            return False, 0.0, metrics
            
        # 2. Stderr 錯誤捕捉 (權重 0.25)
        if not metrics["no_traceback"]:
            metrics["deductions"].append("Python traceback detected in stderr")
            return False, 0.2, metrics
            
        # 3. 預期簽名與輸出檢驗 (權重 0.25)
        score = 0.75
        if expected_signatures:
            for sig in expected_signatures:
                if sig not in stdout:
                    metrics["signatures_matched"] = False
                    metrics["deductions"].append(f"Missing expected signature: '{sig}'")
                    
            if metrics["signatures_matched"]:
                score += 0.25
            else:
                score -= 0.25
        else:
            score += 0.25
            
        passed = (exit_code == 0) and metrics["no_traceback"] and metrics["signatures_matched"]
        return passed, max(0.0, min(1.0, score)), metrics

    def compute_grpo_advantages(self, rewards_group: List[float]) -> List[float]:
        """
        GRPO (Group Relative Policy Optimization) 群組相對優勢度歸一化：
        A_i = (r_i - mean(R)) / std(R)
        若全部相同則回傳 0.0，杜絕 Critic Network 膨脹。
        """
        if not rewards_group:
            return []
            
        n = len(rewards_group)
        if n == 1:
            return [1.0 if rewards_group[0] > 0 else -1.0]
            
        mean_r = sum(rewards_group) / n
        variance = sum((r - mean_r) ** 2 for r in rewards_group) / n
        std_r = variance ** 0.5
        
        if std_r < 1e-6:
            return [0.0 for _ in rewards_group]
            
        return [(r - mean_r) / std_r for r in rewards_group]
