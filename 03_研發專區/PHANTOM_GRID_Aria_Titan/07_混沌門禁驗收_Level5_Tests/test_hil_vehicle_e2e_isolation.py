# -*- coding: utf-8 -*-
"""
PHANToM Grid :: Level 5 混沌門禁驗收 (test_hil_vehicle_e2e_isolation.py)
模組代號: PG-MOD-14-HIL-E2E
功能: 車規級實車介面 (CAN-FD / SOME-IP / gPTP) 1,500 輪極限混沌壓測與海關門禁驗收
"""
import sys, os

if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

current_dir = os.path.dirname(os.path.abspath(__file__))
titan_root = os.path.dirname(current_dir)
hil_dir = os.path.join(titan_root, "06_實車介面與通訊_Level4_VehicleHIL", "canfd_protocol_engine")
if hil_dir not in sys.path:
    sys.path.insert(0, hil_dir)

from run_test_task import run_1500_chaos_stress_test

def test_hil_vehicle_e2e_isolation_gate():
    receipt = run_1500_chaos_stress_test()
    assert "PG-RECEIPT-HIL" in receipt
    assert "ASIL-D VERIFIED" in receipt
    print(receipt)

if __name__ == '__main__':
    test_hil_vehicle_e2e_isolation_gate()
