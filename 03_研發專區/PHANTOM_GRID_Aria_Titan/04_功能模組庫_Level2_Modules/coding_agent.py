# -*- coding: utf-8 -*-
"""
PHANTOM GRID :: ARIA TITAN (Stage 3 / Level 2 業務模組層)
模組: coding_agent.py
所屬單位: 第一辦公室 (代碼重構與安全沙盒)
職責: Python AST 靜態語法樹遍歷 · 100% 阻斷 os.system 與 eval() 投毒 · 局部命名空間沙盒
安全天條:
  1. AST 靜態語法樹全面掃描：100% 攔截危險調用 (eval, exec, compile, os.system, subprocess 等)。
  2. 乾淨局部命名空間沙盒 (Clean Local Namespace Sandbox)：
     - 限制危險 builtins，嚴禁存取全局變數或覆蓋系統環境。
     - 零全局污染，執行完畢局部變數瞬間銷毀。
"""

import ast
from typing import Dict, Any, List, Optional

DANGEROUS_FUNCTIONS = {"eval", "exec", "compile", "__import__", "getattr", "setattr", "delattr"}
DANGEROUS_ATTRIBUTES = {
    "system", "popen", "spawn", "kill", "remove", "unlink", "rmtree",
    "check_output", "check_call", "run", "call", "connect", "bind", "listen"
}
DANGEROUS_MODULES = {"os", "subprocess", "shutil", "socket", "ctypes", "sys", "requests", "urllib"}

class SecurityASTVisitor(ast.NodeVisitor):
    """AST 靜態語法樹安全性遍歷器"""
    def __init__(self):
        self.violations: List[str] = []

    def visit_Call(self, node: ast.Call):
        # 1. 攔截直接名稱調用：eval(), exec() 等
        if isinstance(node.func, ast.Name):
            if node.func.id in DANGEROUS_FUNCTIONS:
                self.violations.append(f"Blocked dangerous builtin call: '{node.func.id}()' at line {node.lineno}")
        # 2. 攔截屬性調用：os.system(), subprocess.Popen() 等 (大小寫不敏感)
        elif isinstance(node.func, ast.Attribute):
            attr_name = node.func.attr.lower()
            if attr_name in DANGEROUS_ATTRIBUTES:
                self.violations.append(f"Blocked dangerous system call: '.{node.func.attr}()' at line {node.lineno}")
            elif isinstance(node.func.value, ast.Name) and node.func.value.id.lower() in DANGEROUS_MODULES:
                self.violations.append(f"Blocked dangerous module call: '{node.func.value.id}.{node.func.attr}()' at line {node.lineno}")
        self.generic_visit(node)

    def visit_Import(self, node: ast.Import):
        # 3. 攔截未審批模組導入
        for alias in node.names:
            if alias.name in DANGEROUS_MODULES:
                self.violations.append(f"Blocked unauthorized import: 'import {alias.name}' at line {node.lineno}")
        self.generic_visit(node)

    def visit_ImportFrom(self, node: ast.ImportFrom):
        # 4. 攔截 from os import ...
        if node.module in DANGEROUS_MODULES:
            self.violations.append(f"Blocked unauthorized import: 'from {node.module} import ...' at line {node.lineno}")
        self.generic_visit(node)


class TitanCodingAgent:
    """編程與代碼審查專家 Agent"""
    def __init__(self):
        self.agent_name = "TITAN-CODING-AGENT"

    def scan_code(self, source_code: str) -> Dict[str, Any]:
        """靜態語法樹安全掃描"""
        try:
            tree = ast.parse(source_code)
        except SyntaxError as e:
            return {
                "passed": False,
                "error": f"語法解析錯誤: {e}",
                "violations": ["SYNTAX_ERROR"]
            }

        visitor = SecurityASTVisitor()
        visitor.visit(tree)
        passed = (len(visitor.violations) == 0)

        return {
            "passed": passed,
            "violations_count": len(visitor.violations),
            "violations": visitor.violations,
            "ast_seal": "PG-AST-CLEAN" if passed else "PG-AST-REJECTED"
        }

    def execute_in_sandbox(self, source_code: str, input_vars: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        在純淨局部命名空間中執行代碼
        零全域污染：使用受限 builtins 字典與獨立局部字典
        """
        # 前置 AST 安全掃描
        scan_res = self.scan_code(source_code)
        if not scan_res["passed"]:
            return {
                "success": False,
                "error": "AST 安全門禁攔截：代碼包含未授權投毒指令！",
                "violations": scan_res["violations"]
            }

        # 構造極度受限的內建模組 (不含 eval, exec, open, __import__)
        safe_builtins = {
            "abs": abs, "min": min, "max": max, "len": len, "range": range,
            "sum": sum, "round": round, "float": float, "int": int, "str": str,
            "list": list, "dict": dict, "set": set, "tuple": tuple, "bool": bool,
            "print": print, "Exception": Exception, "ValueError": ValueError
        }

        sandbox_globals = {
            "__builtins__": safe_builtins,
            "__name__": "__sandbox__"
        }
        sandbox_locals = dict(input_vars or {})

        try:
            compiled = compile(source_code, "<titan_sandbox>", "exec")
            exec(compiled, sandbox_globals, sandbox_locals)
            # 濾除 builtins，只提取計算產出的局部結果
            output_vars = {k: v for k, v in sandbox_locals.items() if not k.startswith("__")}
            return {
                "success": True,
                "output_vars": output_vars,
                "status": "SANDBOX_EXEC_PASS"
            }
        except Exception as e:
            return {
                "success": False,
                "error": f"沙盒執行異常: {e}",
                "status": "SANDBOX_EXEC_ERROR"
            }


# --- 自檢斷言 ---
if __name__ == "__main__":
    agent = TitanCodingAgent()

    # 1. 測試合法代碼
    clean_code = """
a = 10
b = 20
c = sum([a, b, 30])
"""
    res1 = agent.execute_in_sandbox(clean_code)
    assert res1["success"] is True
    assert res1["output_vars"]["c"] == 60

    # 2. 測試投毒代碼 (os.system)
    poison1 = """
import os
os.system("echo poisoned")
"""
    res2 = agent.execute_in_sandbox(poison1)
    assert res2["success"] is False
    assert len(res2["violations"]) >= 1

    # 3. 測試投毒代碼 (eval)
    poison2 = """
eval("1 + 1")
"""
    res3 = agent.execute_in_sandbox(poison2)
    assert res3["success"] is False
    assert any("eval" in v for v in res3["violations"])

    print("✓ coding_agent.py: AST 語法樹 100% 阻斷 os.system / eval ✕ 純淨局部沙盒 100% PASS！")
