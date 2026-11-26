# -*- coding: utf-8 -*-
"""
PHANToM Grid :: Cognitive Evolution Module (Room 5)
Bionic Sleep Memory Consolidator (Offline Distillation & Truth Extraction)
Author: Office 1 Sapper & Little Xiaomi
Supervisor: Acting Commander Xiaomi
Reference: Complementary Learning Systems (CLS), MemVerse (2024)
Invariant: Zero Context Bloat, Autonomous Rule Distillation
"""

from typing import List, Dict, Any, Tuple
import time

class BionicSleepConsolidator:
    """
    仿生雙相「睡眠記憶鞏固」離線蒸餾引擎：
    在系統閒置或離線時啟動，遍歷日間累積的高熵情節軌跡，
    執行「重放打分 ➔ 噪聲修剪 ➔ 不變量真理提煉」，
    將痛點與修復封裝成法典條文，注入 Rule 44 避坑庫。
    """
    
    def __init__(self, idle_timeout_sec: float = 30.0):
        self.idle_timeout_sec = idle_timeout_sec
        self.last_wake_time = time.time()
        
    def record_activity(self):
        """記錄在線活躍時間戳"""
        self.last_wake_time = time.time()
        
    def is_sleep_due(self) -> bool:
        """判定系統是否達到閒置睡眠門檻"""
        return (time.time() - self.last_wake_time) >= self.idle_timeout_sec

    def prune_and_consolidate(self, episodic_traces: List[Dict[str, Any]]) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
        """
        執行睡眠鞏固管線：
        1. 噪聲修剪：過濾 exit_code == 0 且無新穎性的平凡輪詢
        2. 真理提煉：將失敗（exit_code != 0）且已修復的軌跡提煉為法典卡片
        返回: (修剪後的精簡歷史, 提煉出的真理法典條目列表)
        """
        pruned_history = []
        distilled_rules = []
        
        for trace in episodic_traces:
            exit_code = trace.get("exit_code", 0)
            error_msg = trace.get("error_msg", "")
            action = trace.get("action", "")
            remedy = trace.get("remedy", "")
            
            # 若為乾淨執行且無特殊標記，修剪壓縮為摘要標籤
            if exit_code == 0 and not remedy:
                pruned_history.append({
                    "action": action,
                    "status": "PASS_CLEAN",
                    "timestamp": trace.get("timestamp", time.time())
                })
            else:
                # 捕獲到踩坑或修復經驗，提煉為真理規則
                rule_item = {
                    "fault_pattern": error_msg[:120] if error_msg else "Unknown fault",
                    "action_context": action,
                    "immutable_rule": remedy or f"Avoid pattern in '{action}'",
                    "distilled_at": time.time(),
                    "status": "IMMUNIZED"
                }
                distilled_rules.append(rule_item)
                pruned_history.append({
                    "action": action,
                    "status": "DISTILLED_TO_ARMOR",
                    "timestamp": trace.get("timestamp", time.time())
                })
                
        return pruned_history, distilled_rules
