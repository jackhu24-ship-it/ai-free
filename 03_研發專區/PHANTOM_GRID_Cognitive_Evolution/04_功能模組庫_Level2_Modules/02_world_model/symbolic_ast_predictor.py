# -*- coding: utf-8 -*-
"""
PHANToM Grid :: Cognitive Evolution Module (Room 2)
Symbolic AST Predictor & Latent Causal Sandbox
Author: Office 1 Sapper & Little Xiaomi
Supervisor: Acting Commander Xiaomi
Reference: Meta JEPA (LeCun 2024), Symbolic World Model
Invariant: Zero Destructive Execution, Pre-computation Sandbox
"""

import ast
from typing import Dict, Any, List, Tuple

class SymbolicASTPredictor:
    """
    符號級 AST 代碼依賴與連鎖反應因果推演器 (What-If 心理沙盒)：
    在終端下發實體代碼或命令前，先在幕後解析抽象語法樹 (AST)，
    推演連帶依賴變更、危險破壞性呼叫、與狀態轉移。
    """
    
    FORBIDDEN_CALLS = {
        "os.system", "subprocess.Popen", "shutil.rmtree", 
        "eval", "exec", "__import__", "builtins.eval"
    }
    
    def __init__(self):
        pass
        
    def predict_action_effects(self, python_code: str) -> Tuple[bool, List[str], Dict[str, Any]]:
        """
        對候選代碼執行 What-If 靜態因果推演
        返回: (是否安全無毒, 風險列表, 依賴拓撲特徵)
        """
        risks = []
        features = {
            "functions_defined": [],
            "classes_defined": [],
            "imports": [],
            "has_side_effects": False
        }
        
        try:
            tree = ast.parse(python_code)
        except SyntaxError as e:
            return False, [f"SyntaxError: {str(e)}"], features
            
        for node in ast.walk(tree):
            # 1. 檢測危險系統呼叫
            if isinstance(node, ast.Call):
                call_name = ""
                if isinstance(node.func, ast.Name):
                    call_name = node.func.id
                elif isinstance(node.func, ast.Attribute):
                    val = getattr(node.func.value, "id", "")
                    call_name = f"{val}.{node.func.attr}"
                    
                if call_name in self.FORBIDDEN_CALLS:
                    risks.append(f"Forbidden destructive call detected: '{call_name}'")
                    features["has_side_effects"] = True
                    
            # 2. 抽取匯入與定義
            elif isinstance(node, ast.Import):
                for alias in node.names:
                    features["imports"].append(alias.name)
            elif isinstance(node, ast.ImportFrom):
                mod = node.module or ""
                for alias in node.names:
                    features["imports"].append(f"{mod}.{alias.name}")
            elif isinstance(node, ast.FunctionDef):
                features["functions_defined"].append(node.name)
            elif isinstance(node, ast.ClassDef):
                features["classes_defined"].append(node.name)
                
        is_safe = len(risks) == 0
        return is_safe, risks, features
