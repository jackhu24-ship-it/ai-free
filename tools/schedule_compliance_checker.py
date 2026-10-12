# -*- coding: utf-8 -*-
"""
Scheduled Compliance & ESG Audit Runner
Executes hourly / 12-hourly continuous compliance cross-checks.
"""

import sys
import os
import time

if sys.platform == "win32":
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    if hasattr(sys.stderr, 'reconfigure'):
        sys.stderr.reconfigure(encoding='utf-8', errors='replace')

sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))
from compliance_cross_checker import cross_check_esg_compliance


def run_scheduled_compliance():
    print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] Triggering Scheduled Compliance Audit...")
    res = cross_check_esg_compliance()
    print(f"Scheduled Compliance Audit Result: {res['status']} 🟢")
    return res


if __name__ == "__main__":
    run_scheduled_compliance()
