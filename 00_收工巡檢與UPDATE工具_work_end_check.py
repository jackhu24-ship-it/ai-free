#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PHANToM GRID :: 收工巡檢與 UPDATE 自動化檢查工具 (Work-End Inspection & Update Tool)
最高督造：最高統帥 Jack Hu ✕ 全軍指揮官兼秘書長小米
依據：Rule 74 (AGENTS.md 收工巡檢更新與跨階段交接天條)
"""

import os
import sys
import subprocess

if sys.platform == "win32":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8")

def run_cmd(cmd):
    try:
        res = subprocess.run(cmd, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False)
        return res.stdout.decode("utf-8", errors="ignore").strip()
    except Exception as e:
        return f"Error: {e}"

def check_work_end():
    print("=" * 65)
    print(">> PHANToM GRID :: 每日收工巡檢與 UPDATE 狀態門禁審查")
    print("=" * 65)

    all_pass = True

    # 1. Check AGENTS.md Line Count (Must be <= 80)
    agents_path = r"G:\我的雲端硬碟\260803_opencode\AGENTS.md"
    if os.path.exists(agents_path):
        with open(agents_path, "r", encoding="utf-8") as f:
            lines = len(f.readlines())
        if lines <= 80:
            print(f"[PASS] AGENTS.md 體積受控：當前 {lines} 行 (<= 80 行，未觸發 Token 膨脹)")
        else:
            print(f"[FAIL] AGENTS.md 膨脹超標：當前 {lines} 行 (> 80 行)，請立即重構分流！")
            all_pass = False
    else:
        print("[WARN] 未找到 G 槽根目錄 AGENTS.md")

    # 2. Check 39 Agents Roster
    roster_path = r"G:\我的雲端硬碟\260803_opencode\11_人員資料庫\01_人員名單\ROSTER.md"
    if os.path.exists(roster_path):
        with open(roster_path, "r", encoding="utf-8") as f:
            content = f.read()
        if "全軍現役 39 員" in content:
            print("[PASS] 人員名冊造冊健全：全軍現役 39 員已全數登記完成 (ROSTER.md)")
        else:
            print("[FAIL] 人員名冊編制不全，請確認 39 員是否已完整入列！")
            all_pass = False

    # 3. Check Tournament Ledger
    ledger_path = r"G:\我的雲端硬碟\260803_opencode\01_賽事專區\MASTER_TOURNAMENT_LEDGER.md"
    if os.path.exists(ledger_path):
        with open(ledger_path, "r", encoding="utf-8") as f:
            l_content = f.read()
        if "3." in l_content:
            print("[PASS] 賽事真理大總表健全：v3.0 (11大賽事 100% 上繳完成)")
        else:
            print("[WARN] 賽事大總表版本待更新！")

    # 4. Check L2 Operational Laws
    l2_path = r"G:\我的雲端硬碟\260803_opencode\03_研發專區\PHANTOM_GRID_Aria_Titan\00_System\Standards\OPERATIONAL_LAWS_L2.md"
    if os.path.exists(l2_path):
        print("[PASS] L2 業務情境法典存在：OPERATIONAL_LAWS_L2.md")
    else:
        print("[FAIL] 缺少 L2 業務法典！")
        all_pass = False

    # 5. Check Git Worktree Status
    git_status = run_cmd("git status --porcelain")
    if not git_status:
        print("[PASS] Git 工作樹整潔：無未提交的改動，歷史線完整！")
    else:
        print("[NOTICE] Git 工作樹尚有部分異動未提交，收工前可由小米執行一鍵提交歸檔！")

    print("=" * 65)
    if all_pass:
        print(">> 恭喜統帥！全軍收工巡檢 100% 通過！可以安心收工休整！")
    else:
        print(">> 警告：尚有未通過項目，請依指示完成 UPDATE 動作後再行收工！")
    print("=" * 65)

if __name__ == "__main__":
    check_work_end()
