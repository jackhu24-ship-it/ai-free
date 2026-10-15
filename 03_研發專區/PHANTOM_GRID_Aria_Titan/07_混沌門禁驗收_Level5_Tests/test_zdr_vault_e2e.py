# -*- coding: utf-8 -*-
"""Level 5 驗收: 保險庫測試"""
import sys, os
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)
from test_vault_e2e_isolation import test_vault_e2e_isolation_gate

if __name__ == '__main__':
    test_vault_e2e_isolation_gate()
