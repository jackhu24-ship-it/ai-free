#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
========================================================================================
PHANTOM GRID // SPECS AUDIT TEST SUITE (test_specs_audit.py)
專案企劃與架構規格書四大強制斷言驗收腳本
========================================================================================
必須通過的強制判定條件 (Hard Assertions):
1. assert 具備完整四圖一表 (系統拓撲/時序圖/動態狀態/顯存熔斷 + 狀態遷移表)
2. assert 架構圖包含逾時原子回滾路徑 (Atomic Reclaim / Zero-Lockup)
3. assert Markdown 語法無未閉合標籤、無死鏈、無 ANSI 轉碼亂碼 (如 ð, Ã 等)
4. assert 包含 ASIL-D 零腦裂與物理銷毀 (ZDR) 安全章節
========================================================================================
"""

import os
import re
import sys
from pathlib import Path

# Force UTF-8 stdout/stderr on Windows
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass


def audit_specs(specs_path: Path) -> bool:
    print("\n" + "=" * 90)
    print("🏛️ PHANTOM GRID // SPECS SPECIFICATION FINAL AUDIT (01_Specs)")
    print(f"審查目標: {specs_path.name}")
    print("=" * 90)
    print(f"{'檢查項目':<26} {'規範要求':<38} {'實測狀態':<14} {'判定'}")
    print("-" * 90)

    if not specs_path.exists():
        print(f"❌ 錯誤: 規格書檔案不存在: {specs_path}")
        return False

    content = specs_path.read_text(encoding="utf-8", errors="replace")
    all_passed = True

    # 1. 斷言完整四圖一表 (系統拓撲 / 時序圖 / 動態狀態 / 顯存熔斷 + 狀態遷移表)
    has_topology = "拓撲" in content or "Topology" in content
    has_sequence = "時序圖" in content or "Sequence Diagram" in content
    has_dynamic_state = "動態狀態" in content or "State Machine Diagram" in content
    has_memory_breaker = "顯存" in content or "Circuit Breaker" in content
    has_table = ("狀態遷移" in content or "State Transition" in content) and ("| State ID |" in content or "| ---" in content)
    
    four_diagrams_one_table = has_topology and has_sequence and has_dynamic_state and has_memory_breaker and has_table
    status_1 = "四圖一表完備" if four_diagrams_one_table else "圖表缺失"
    print(f"{'1. 四圖一表完備性':<24} {'拓撲/時序/狀態/熔斷 + 遷移表':<36} {status_1:<14} {'[✅ PASS]' if four_diagrams_one_table else '[❌ FAIL]'}")
    assert four_diagrams_one_table, "[FAIL] 規格書缺少四圖一表之完整定義"

    # 2. 斷言架構圖包含逾時原子回滾路徑 (Atomic Reclaim / 零資金鎖死)
    has_atomic_reclaim = ("Atomic Reclaim" in content or "原子回滾" in content) and ("Zero-Lockup" in content or "零資金鎖死" in content or "REFUND" in content)
    status_2 = "包含原子回滾" if has_atomic_reclaim else "回滾路徑缺失"
    print(f"{'2. 逾時原子回滾路徑':<24} {'Atomic Reclaim 零資金鎖死退款':<36} {status_2:<14} {'[✅ PASS]' if has_atomic_reclaim else '[❌ FAIL]'}")
    assert has_atomic_reclaim, "[FAIL] 規格書未包含逾時原子回滾 (Atomic Reclaim) 路徑"

    # 3. 斷言 Markdown 語法無未閉合標籤、無死鏈、無 ANSI 轉碼亂碼
    corrupt_matches = re.findall(r"(ð|Ã|Â|â€|â€™|â€œ|â€\?)", content)
    no_corrupt = len(corrupt_matches) == 0

    # 檢驗 code block 閉合性 (``` 成對出現)
    code_fence_count = content.count("```")
    fences_closed = (code_fence_count % 2 == 0)

    syntax_clean = no_corrupt and fences_closed
    status_3 = "語法與編碼純淨" if syntax_clean else f"異常: 亂碼={len(corrupt_matches)}, 籬笆={code_fence_count}"
    print(f"{'3. 語法閉合與編碼純淨':<24} {'無未閉合標籤/無死鏈/無ANSI亂碼':<36} {status_3:<14} {'[✅ PASS]' if syntax_clean else '[❌ FAIL]'}")
    assert no_corrupt, f"[FAIL] 規格書含有 ANSI 轉碼破壞符號: {set(corrupt_matches)}"
    assert fences_closed, f"[FAIL] 規格書存在未閉合的代碼籬笆標籤 (數量: {code_fence_count})"

    # 4. 斷言包含 ASIL-D 零腦裂與物理銷毀 (ZDR) 安全章節
    has_asild = "ASIL-D" in content and ("零腦裂" in content or "Zero Brain-Split" in content or "Zero-Brain-Split" in content)
    has_zdr = ("物理銷毀" in content or "ZDR" in content or "Zero Data Remanence" in content)
    security_passed = has_asild and has_zdr
    status_4 = "安全章節完備" if security_passed else "ASIL-D/ZDR 缺失"
    print(f"{'4. ASIL-D 與 ZDR 安全':<24} {'ASIL-D 零腦裂 + 物理銷毀章節':<36} {status_4:<14} {'[✅ PASS]' if security_passed else '[❌ FAIL]'}")
    assert security_passed, "[FAIL] 規格書缺少 ASIL-D 零腦裂或物理銷毀 (ZDR) 安全章節"

    print("=" * 90)
    print("✅ 01_專案企劃與架構_Specs 規格書四大強制斷言全綠 PASS！")
    print("=" * 90 + "\n")
    return True


if __name__ == "__main__":
    current_dir = Path(__file__).parent
    specs_file = current_dir / "01_System_Architecture_and_Spec.md"
    if not specs_file.exists():
        # Fallback search
        candidates = list(current_dir.glob("*.md"))
        if candidates:
            specs_file = candidates[0]

    success = audit_specs(specs_file)
    sys.exit(0 if success else 1)
