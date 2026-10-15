# -*- coding: utf-8 -*-
"""
PHANToM Grid :: Level 5 混沌門禁驗收 (test_swarm_e2e_isolation.py)
模組代號: PG-MOD-07-SWARM-E2E
功能: 異質叢集共識與 DvP 原子排程端到端隔離壓測
"""
import sys, os

if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

current_dir = os.path.dirname(os.path.abspath(__file__))
titan_root = os.path.dirname(current_dir)
mod_dir = os.path.join(titan_root, "04_功能模組庫_Level2_Modules", "swarm_consensus")
if mod_dir not in sys.path:
    sys.path.insert(0, mod_dir)

from run_test_task import run_1500_chaos_stress_test

def test_swarm_e2e_isolation_gate():
    receipt = run_1500_chaos_stress_test()
    assert "PG-RECEIPT-SWARM" in receipt
    print(receipt)

if __name__ == '__main__':
    test_swarm_e2e_isolation_gate()
