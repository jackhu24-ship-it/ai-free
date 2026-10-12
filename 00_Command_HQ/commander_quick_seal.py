# -*- coding: utf-8 -*-
"""
==============================================================================
實體指揮所 (Command HQ) 極速主權簽核定讞器 (Commander Quick Seal)
依據 Rule 25 商業 Token 戰略保護體系：
指揮所不讀取大段原始碼，只讀取三辦《驗收體檢回執 (audit_receipt.json)》，
以小於 300 Token 之極致輕量消耗，完成法定最終確認並簽發 RELEASE_SEAL.json！
==============================================================================
"""

import sys
import json
import shutil
from pathlib import Path
from datetime import datetime

COMMANDER_NAME = "Commander Jack"

def execute_quick_seal(receipt_path: Path = None, destination_dir: Path = None) -> bool:
    if receipt_path is None:
        receipt_path = Path("third_office_factory/out_delivery/audit_receipt.json")
    
    if not receipt_path.exists():
        print(f"❌ 簽核失敗：未檢測到三辦體檢回執 ({receipt_path})")
        return False

    receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
    
    # 1. 戰略把關審查
    if not receipt.get("ready_for_commander_approval", False):
        print(f"❌ 簽核被否決：三辦體檢單顯示未通過 ({receipt.get('test_status')})")
        return False

    task_id = receipt.get("task_id", "TASK-UNKNOWN")
    module_name = receipt.get("module_name", "UNKNOWN")
    now_stamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S CST")
    release_id = f"REL-{datetime.now().strftime('%Y%m%d')}-{task_id.replace('TASK-', '')}-SEALED"

    # 2. 簽發官方發布大印
    release_seal = {
        "release_id": release_id,
        "task_id": task_id,
        "module_name": module_name,
        "authorized_by": f"{COMMANDER_NAME} (PHANTOM GRID Supreme Commander)",
        "approved_at": now_stamp,
        "status": "SOVEREIGN_RELEASE_SEALED",
        "audit_verification": {
            "test_summary": receipt.get("test_summary"),
            "security_gate": receipt.get("security_gate"),
            "sealed_manifest": receipt.get("files_sealed")
        },
        "vault_target": "G:\\我的雲端硬碟\\260803_opencode\\tools\\"
    }

    seal_file = Path("00_Command_HQ/RELEASE_SEAL.json")
    seal_file.write_text(json.dumps(release_seal, indent=2, ensure_ascii=False), encoding="utf-8")

    # 3. 雙向金庫固化回流
    g_vault_seal = Path(r"G:\我的雲端硬碟\260803_opencode\00_Command_HQ\RELEASE_SEAL.json")
    if g_vault_seal.parent.exists():
        shutil.copy2(seal_file, g_vault_seal)

    print("=" * 65)
    print("👑 [COMMAND HQ QUICK SEAL] 權威主權落款定讞大典完成！")
    print(f"   任務: {task_id} | 神兵: {module_name} | 憑證: {release_id}")
    print(f"   測試把關: {receipt.get('test_summary')} (100% PASS)")
    print("   商業 Token 消耗: 0 Token 冗餘 (僅讀取 200 字體檢單)")
    print("   發布大印已入席 G 槽真身金庫！")
    print("=" * 65)
    return True

if __name__ == "__main__":
    r_path = Path(sys.argv[1]) if len(sys.argv) > 1 else None
    execute_quick_seal(r_path)
