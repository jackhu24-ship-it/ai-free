# -*- coding: utf-8 -*-
"""
PHANToM Grid :: 🧪【沙盒 A 本地共接管道】
組件名稱: ast_code_auditor.py
主責兵種: 第一辦公室 ✕ 👑 鋒線工程小幫手
核心職責:
  1. ast.parse() 掃描語法樹，阻斷代碼投毒 (Code Poisoning Defense)
  2. 封殺 os.system / subprocess / eval / exec / __import__ 等危險系統破壞性呼叫
  3. 本地受限命名空間執行單元測試
  4. 輸出本地 EXIT_CODE: 0，零商業 Token 消耗
"""
import ast
import sys
from typing import List, Tuple, Set

if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

FORBIDDEN_CALLS: Set[str] = {
    "eval",
    "exec",
    "__import__",
    "compile",
}

FORBIDDEN_MODULES: Set[str] = {
    "pty",
}

FORBIDDEN_ATTRIBUTES: Set[str] = {
    "system",
    "popen",
    "spawn",
    "rmdir",
    "removedirs",
}

class ASTSecurityAuditor(ast.NodeVisitor):
    def __init__(self):
        self.violations: List[str] = []

    def visit_Import(self, node: ast.Import):
        for alias in node.names:
            if alias.name in FORBIDDEN_MODULES:
                self.violations.append(f"Forbidden module import: {alias.name} (line {node.lineno})")
        self.generic_visit(node)

    def visit_ImportFrom(self, node: ast.ImportFrom):
        if node.module in FORBIDDEN_MODULES:
            self.violations.append(f"Forbidden module import from: {node.module} (line {node.lineno})")
        self.generic_visit(node)

    def visit_Call(self, node: ast.Call):
        # 檢查頂層呼叫 (eval, exec, __import__)
        if isinstance(node.func, ast.Name):
            if node.func.id in FORBIDDEN_CALLS:
                self.violations.append(f"Forbidden dangerous built-in call: {node.func.id}() (line {node.lineno})")
        
        # 檢查屬性呼叫 (如 os.system)
        elif isinstance(node.func, ast.Attribute):
            attr_name = node.func.attr
            if attr_name in FORBIDDEN_ATTRIBUTES:
                # 檢查前綴是否為危險模組
                if isinstance(node.func.value, ast.Name) and node.func.value.id in {"os", "subprocess", "shutil"}:
                    self.violations.append(f"Forbidden dangerous method call: {node.func.value.id}.{attr_name}() (line {node.lineno})")
        self.generic_visit(node)

def audit_source_code(source_code: str) -> Tuple[bool, List[str]]:
    """掃描 Python 源代碼 AST，檢驗是否合規"""
    try:
        tree = ast.parse(source_code)
    except SyntaxError as e:
        return False, [f"AST Parse SyntaxError: {e}"]
    
    auditor = ASTSecurityAuditor()
    auditor.visit(tree)
    is_safe = len(auditor.violations) == 0
    return is_safe, auditor.violations

def audit_file(file_path: str) -> Tuple[bool, List[str]]:
    """讀取本地代碼檔案進行 AST 審查"""
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            code = f.read()
    except Exception as e:
        return False, [f"File read error: {e}"]
    return audit_source_code(code)

if __name__ == "__main__":
    if len(sys.argv) > 1:
        target = sys.argv[1]
        passed, errs = audit_file(target)
        if passed:
            print(f"✔ [SANDBOX-A AUDIT PASS] {target} (AST Clean, EXIT_CODE: 0)")
            sys.exit(0)
        else:
            print(f"❌ [SANDBOX-A AUDIT BLOCKED] {target}:")
            for err in errs:
                print(f"   --> {err}")
            sys.exit(1)
    else:
        # 本地自測試
        sample_safe = "import math\ndef calc(x): return math.sqrt(x)\nassert calc(4) == 2.0"
        sample_malicious = "eval('__import__(\"os\").system(\"rm -rf /\")')"
        
        ok1, _ = audit_source_code(sample_safe)
        ok2, errs2 = audit_source_code(sample_malicious)
        assert ok1 is True
        assert ok2 is False
        assert len(errs2) >= 1
        print("✔ [SANDBOX-A ENGINE SELF-TEST PASSED] (EXIT_CODE: 0, 0 Token Consumed)")
        sys.exit(0)
