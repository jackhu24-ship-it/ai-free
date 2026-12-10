# -*- coding: utf-8 -*-
"""
PHANToM Grid :: Level 5 混沌門禁驗收 (test_perception_e2e_isolation.py)
模組代號: PG-MOD-06-PERCEPTION-E2E
功能: 邊緣感知端到端隔離壓測與 ZDR 銷毀驗收
"""
import sys, os

if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

current_dir = os.path.dirname(os.path.abspath(__file__))
titan_root = os.path.dirname(current_dir)
mod_dir = os.path.join(titan_root, "04_功能模組庫_Level2_Modules", "edge_perception_stream")
if mod_dir not in sys.path:
    sys.path.insert(0, mod_dir)

from run_test_task import run_level5_test_task

def test_perception_e2e_isolation_gate():
    assert run_level5_test_task() is True

if __name__ == '__main__':
    test_perception_e2e_isolation_gate()
