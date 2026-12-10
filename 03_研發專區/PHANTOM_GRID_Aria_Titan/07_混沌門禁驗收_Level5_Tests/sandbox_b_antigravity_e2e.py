# -*- coding: utf-8 -*-
"""
PHANToM Grid :: 抽屜 7 混沌門禁驗收
測試名稱: sandbox_b_antigravity_e2e.py
主責兵種: ⚡ 第三辦公室 (自動化管線與壓測特遣隊)
核心驗證: 【沙盒 B】遠端 Linux 容器 1,500 次混沌壓測與單行 Hash 回執驗收 (<= 20 Tokens)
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

from antigravity_bridge import run_cloud_sandbox_b

def test_sandbox_b_gate():
    receipt = run_cloud_sandbox_b("PG-MOD-TITAN-E2E")
    assert "PG-RECEIPT-" in receipt
    assert "1500_PASS" in receipt
    assert "ZDR=0.00MB" in receipt
    print(receipt)

if __name__ == "__main__":
    test_sandbox_b_gate()
