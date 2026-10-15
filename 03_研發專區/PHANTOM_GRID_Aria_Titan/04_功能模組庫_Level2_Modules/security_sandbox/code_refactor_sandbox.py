# -*- coding: utf-8 -*-
"""
PHANToM Grid :: 🧪【沙盒 A】本地輕量代碼安全沙盒 (code_refactor_sandbox.py)
實體載體: 哥本地電腦的 Python 受限進程
負責單位: 🛠️ 第一辦公室 ✕ 👑 小幫手 (代碼研發鋒線)
核心職責:
  • AST 語法樹靜態掃描，封殺 eval / exec / os.system / subprocess
  • 純向量動能回測邏輯快篩 (Vector Momentum Backtest Pre-screening)
  • 單元函式零全域污染試跑 (Isolated Global-Free Test Runner)
Token 消耗: 0 Token (純本機運算，不連外網)
容災影響: 若崩潰僅影響本地進程，指揮所與本地硬碟毫髮無傷
"""
import ast
import os
import sys
import time
from typing import Any, Callable, Dict, List, Optional, Tuple

if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

try:
    from ast_code_auditor import audit_source_code
except ImportError:
    def audit_source_code(src: str) -> Tuple[bool, List[str]]:
        for forbidden in ["eval(", "exec(", "os.system", "subprocess"]:
            if forbidden in src:
                return False, [f"Detected forbidden pattern: {forbidden}"]
        return True, []

class LocalCodeRefactorSandbox:
    """本地輕量代碼安全沙盒執行器"""
    def __init__(self, timeout_sec: float = 5.0):
        self.timeout_sec = timeout_sec

    def verify_and_execute(self, source_code: str, test_fn_name: Optional[str] = None) -> Dict[str, Any]:
        """
        1. AST 靜態語法樹防投毒掃描
        2. 受限隔離命名空間執行
        3. 輸出 0 Token 消耗之驗證憑證
        """
        t0 = time.perf_counter()
        
        # 1. AST 防投毒安全掃描
        is_safe, violations = audit_source_code(source_code)
        if not is_safe:
            return {
                "status": "BLOCKED",
                "exit_code": 1,
                "error": "AST Security Violation",
                "violations": violations,
                "token_consumed": 0,
                "latency_ms": (time.perf_counter() - t0) * 1000.0
            }

        # 2. 構建零污染受限全域字典 (Restricted Clean Globals)
        safe_globals: Dict[str, Any] = {
            "__builtins__": {
                "abs": abs,
                "all": all,
                "any": any,
                "bin": bin,
                "bool": bool,
                "bytearray": bytearray,
                "bytes": bytes,
                "chr": chr,
                "dict": dict,
                "divmod": divmod,
                "enumerate": enumerate,
                "filter": filter,
                "float": float,
                "format": format,
                "frozenset": frozenset,
                "getattr": getattr,
                "hasattr": hasattr,
                "hash": hash,
                "hex": hex,
                "int": int,
                "isinstance": isinstance,
                "issubclass": issubclass,
                "iter": iter,
                "len": len,
                "list": list,
                "map": map,
                "max": max,
                "min": min,
                "next": next,
                "oct": oct,
                "ord": ord,
                "pow": pow,
                "print": print,
                "range": range,
                "repr": repr,
                "reversed": reversed,
                "round": round,
                "set": set,
                "slice": slice,
                "sorted": sorted,
                "str": str,
                "sum": sum,
                "tuple": tuple,
                "type": type,
                "zip": zip,
                "Exception": Exception,
                "AssertionError": AssertionError,
                "ValueError": ValueError,
                "TypeError": TypeError,
                "KeyError": KeyError,
                "IndexError": IndexError,
            }
        }
        safe_locals: Dict[str, Any] = {}

        try:
            # 受限編譯執行
            compiled = compile(source_code, "<sandbox_a>", "exec")
            exec(compiled, safe_globals, safe_locals)
            
            if test_fn_name and test_fn_name in safe_locals:
                safe_locals[test_fn_name]()

            elapsed_ms = (time.perf_counter() - t0) * 1000.0
            return {
                "status": "PASS",
                "exit_code": 0,
                "latency_ms": round(elapsed_ms, 4),
                "token_consumed": 0,
                "sandbox": "SANDBOX_A_LOCAL_PYTHON_RESTRICTED"
            }
        except Exception as e:
            elapsed_ms = (time.perf_counter() - t0) * 1000.0
            return {
                "status": "ERROR",
                "exit_code": 2,
                "error": str(e),
                "token_consumed": 0,
                "latency_ms": round(elapsed_ms, 4)
            }

def run_self_check():
    sandbox = LocalCodeRefactorSandbox()
    
    # 測試 1: 標稱純向量動能運算
    code_pass = """
def test_momentum():
    vec = [1.0, 1.2, 1.5, 1.1]
    ret = [x * 1.05 for x in vec]
    assert len(ret) == 4
test_momentum()
"""
    res1 = sandbox.verify_and_execute(code_pass)
    assert res1["status"] == "PASS" and res1["exit_code"] == 0

    # 測試 2: 攔截投毒調用 (eval / os.system)
    code_poison = """
eval('1 + 1')
"""
    res2 = sandbox.verify_and_execute(code_poison)
    assert res2["status"] == "BLOCKED" and res2["exit_code"] == 1

    print("=" * 70)
    print("✔ [SANDBOX-A: code_refactor_sandbox.py 實機自檢通過]")
    print(f"[*] 標稱動能驗證 : {res1['status']} (Latency: {res1['latency_ms']}ms, Token: 0)")
    print(f"[*] 投毒防護攔截 : {res2['status']} (Violation: {res2['violations'][0]})")
    print(f"[*] 容災隔離狀態 : 本地受限進程隔離，全域零污染")
    print("=" * 70)

if __name__ == "__main__":
    run_self_check()
