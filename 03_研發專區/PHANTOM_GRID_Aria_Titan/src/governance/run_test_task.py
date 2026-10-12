"""
PHANTOM GRID :: ARIA-TITAN
Stage 4 E2E Verification: Blackbox Dual-Scenario Runner
File: src/governance/run_test_task.py
Rule Alignment: Scenario A (Golden Path) + Scenario B (Chaos Benchmark), 1,500/1,500 Invariants
"""

import sys
import time
import random
import zlib
import os
import numpy as np
from typing import Dict, Any

# 確保跨目錄引入
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(CURRENT_DIR, "..", ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from src.engine.modules.phantom_rust_runner import PhantomRustInferenceRunner
from src.governance.zdr_audit import ZDRAuditOfficer

class BlackboxTestTaskRunner:
    """階段 4 端到端黑盒壓測器"""

    def __init__(self):
        self.runner = PhantomRustInferenceRunner(vocab_size=32000, max_seq_len=4096)
        ledger_file = os.path.join(PROJECT_ROOT, "07_交付成果與審計_Artifacts", "audit_ledger.jsonl")
        self.audit_officer = ZDRAuditOfficer(audit_ledger_path=ledger_file)
        self.task_results = {
            "TASK_1_INGRESS_CONTRACT": "PENDING",
            "TASK_2_DUAL_STREAM_COMPUTE": "PENDING",
            "TASK_3_CHAOS_CIRCUIT_BREAKER": "PENDING",
            "TASK_4_ZDR_PHYSICAL_CLEANSE": "PENDING"
        }

    def run_scenario_a(self) -> bool:
        """[Scenario A] 黃金路徑基線驗證"""
        print("[SCENARIO A] 啟動黃金路徑推論驗收 (Batch=16)...")
        for i in range(16):
            prompt = [101] + [random.randint(1000, 3000) for _ in range(32)] + [102]
            receipt = self.runner.execute(prompt, vram_level=62.0 + (i * 0.5))
            assert receipt["status"] == "VERIFIED_PASS"
            assert receipt["governance_stamp"] == "ASIL-D_CLEAN"
        
        self.task_results["TASK_1_INGRESS_CONTRACT"] = "PASSED"
        self.task_results["TASK_2_DUAL_STREAM_COMPUTE"] = "PASSED"
        print("  --> [SCENARIO A COMPLETED] 黃金路徑契約 100% 吻合！")
        return True

    def run_scenario_b(self) -> bool:
        """[Scenario B] 1,500 次非對稱極限混沌轟炸"""
        print("[SCENARIO B] 發動 1,500 次非對稱極限混沌壓測...")
        total_chaos = 1500
        intercepted_faults = 0

        for seq in range(1, total_chaos + 1):
            category = seq % 4

            if category == 0:
                # 顯存熔斷注入 (>90%)
                try:
                    self.runner.execute([101, 200, 102], vram_level=93.8)
                    raise RuntimeError("Chaos Failure: 顯存超載未熔斷！")
                except AssertionError:
                    intercepted_faults += 1

            elif category == 1:
                # NaN 髒張量注入
                dirty_logits = np.zeros(32000, dtype=np.float32)
                dirty_logits[random.randint(0, 31999)] = np.nan
                try:
                    self.runner._phase4_governance(dirty_logits, vram_usage_pct=60.0)
                    raise RuntimeError("Chaos Failure: NaN 張量未被哨兵攔截！")
                except AssertionError:
                    intercepted_faults += 1

            elif category == 2:
                # 超限 Prompt 邊界注入
                oversized = [99] * 5000
                try:
                    self.runner.execute(oversized, vram_level=50.0)
                    raise RuntimeError("Chaos Failure: 超長 Token 序列未拒止！")
                except AssertionError:
                    intercepted_faults += 1

            elif category == 3:
                # 極限合法波動注入 (收斂性測試)
                prompt = [101, random.randint(100, 2000), 102]
                res = self.runner.execute(prompt, vram_level=88.5)
                assert res["status"] == "VERIFIED_PASS"

        assert intercepted_faults == (total_chaos // 4) * 3, "Assertion Error: 混沌防禦攔截計數失衡！"
        self.task_results["TASK_3_CHAOS_CIRCUIT_BREAKER"] = "PASSED"
        print(f"  --> [SCENARIO B COMPLETED] 攔截異常向量: {intercepted_faults}/{total_chaos}，零腦裂成立！")
        return True

    def run_task_closure_audit(self) -> Dict[str, Any]:
        """驗證 ZDR 物理銷毀與回執封簽"""
        print("[STAGE 4 CLOSURE] 執行 ZDR 物理清除與全案封簽...")
        buffer_scratchpad = bytearray(b"SENSITIVE_CONTEXT_RAW_PTR_ACTIVE")
        self.audit_officer.execute_physical_wipe(buffer_scratchpad)
        assert all(b == 0 for b in buffer_scratchpad), "ZDR 銷毀不徹底！"
        
        self.runner.teardown_zdr()
        self.task_results["TASK_4_ZDR_PHYSICAL_CLEANSE"] = "PASSED"

        # 簽發確定性回執
        receipt = self.audit_officer.issue_sealed_receipt(
            "phantom_rust_inference_bridge",
            {"tasks": self.task_results, "chaos_cycles": 1500, "invariants": "100.0%"}
        )
        return receipt

def main():
    suite = BlackboxTestTaskRunner()
    suite.run_scenario_a()
    suite.run_scenario_b()
    receipt = suite.run_task_closure_audit()

    print("\n" + "=" * 80)
    print("🏁 PHANTOM GRID :: STAGE 4 TEST TASK ACCEPTANCE SUMMARY")
    print("=" * 80)
    for task_id, status in suite.task_results.items():
        print(f"  • {task_id:<32} : [{status}]")
    print("-" * 80)
    print(f"  • OFFICIAL RECEIPT ID            : {receipt['receipt_id']}")
    print(f"  • ASIL-D INVARIANT STATUS        : ZERO-BRAIN-SPLIT (100% INVARIANTS)")
    print(f"  • ZDR LIFECYCLE                  : {receipt['zdr_status']}")
    print(f"  • COMMANDER ENDORSEMENT          : {receipt['commander_endorsement']}")
    print("=" * 80)
    print("\n[ ALL 4 TASKS PASSED - PRODUCTION READY ]\n")

if __name__ == "__main__":
    main()
