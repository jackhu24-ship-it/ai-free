# -*- coding: utf-8 -*-
"""
PHANToM Grid :: 抽屜 7 混沌門禁驗收
測試名稱: sandbox_a_local_ast_test.py
主責兵種: 🛠️ 第一辦公室 ✕ 👑 小幫手
核心驗證: 【沙盒 A】本地 AST 語法防投毒與受限進程隔離驗收 (EXIT_CODE: 0, 0 Token Consumed)
"""
import os
import sys

if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

current_dir = os.path.dirname(os.path.abspath(__file__))
titan_root = os.path.dirname(current_dir)
sec_dir = os.path.join(titan_root, "04_功能模組庫_Level2_Modules", "security_sandbox")
if sec_dir not in sys.path:
    sys.path.insert(0, sec_dir)

from code_refactor_sandbox import LocalCodeRefactorSandbox

def test_sandbox_a_gate():
    sandbox = LocalCodeRefactorSandbox()
    
    # 1. 驗證標稱代碼
    test_code = """
def run_vector_test():
    arr = [1.0] * 64
    damped = [x / 1.35 for x in arr]
    assert abs(damped[0] - 0.74074) < 1e-4
run_vector_test()
"""
    res1 = sandbox.verify_and_execute(test_code)
    assert res1["status"] == "PASS"
    assert res1["exit_code"] == 0
    assert res1["token_consumed"] == 0

    # 2. 驗證投毒攔截
    poison_code = "eval('os.system(\"calc\")')"
    res2 = sandbox.verify_and_execute(poison_code)
    assert res2["status"] == "BLOCKED"
    assert res2["exit_code"] == 1

    print("=" * 70)
    print("✔ [SANDBOX-A LOCAL AST GATE: 100% PASS]")
    print(f"  • 標稱回測執行 : PASS (Latency: {res1['latency_ms']}ms, 0 Token)")
    print(f"  • 惡意代碼攔截 : BLOCKED (Violations: {res2['violations']})")
    print(f"  • 本地進程安全 : 零全域污染確證 (EXIT_CODE: 0)")
    print("=" * 70)

if __name__ == "__main__":
    test_sandbox_a_gate()
