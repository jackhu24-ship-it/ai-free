# -*- coding: utf-8 -*-
"""
PHANToM Grid :: Level 5 混沌門禁驗收 (test_nexus_3000_chaos_e2e.py)
模組代號: PG-MOD-13-NEXUS-E2E
功能: 中央總裝編排大腦端到端全鏈路 1,500 輪極限混沌壓測與海關門禁驗收
"""
import sys, os

if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

current_dir = os.path.dirname(os.path.abspath(__file__))
titan_root = os.path.dirname(current_dir)
orch_dir = os.path.join(titan_root, "05_中樞大腦與路由_Level3_Orchestrator")
if orch_dir not in sys.path:
    sys.path.insert(0, orch_dir)

from run_test_task import run_1500_chaos_stress_test

def test_nexus_chaos_e2e_isolation_gate():
    receipt = run_1500_chaos_stress_test()
    assert "PG-RECEIPT-NEXUS" in receipt
    assert "ASIL-D VERIFIED" in receipt
    print(receipt)

if __name__ == '__main__':
    test_nexus_chaos_e2e_isolation_gate()
