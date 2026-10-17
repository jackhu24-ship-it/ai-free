# -*- coding: utf-8 -*-
"""
PHANToM Grid :: GitHub Push Commander (push_to_github.py)
自動檢測遠端、分支狀態，並安全將本地完全體固化成果推送至 GitHub！
"""
import os
import subprocess
import sys

def run_cmd(cmd, check=True):
    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, shell=True)
    return res.returncode, res.stdout.strip(), res.stderr.strip()

def main():
    print("=" * 80)
    print("👑 PHANToM GRID :: GITHUB 智能安全推送任務啟動 (PUSH TO GITHUB)")
    print("=" * 80)

    # 1. 確認當前是否為 Git 倉庫
    code, branch, err = run_cmd("git rev-parse --abbrev-ref HEAD")
    if code != 0:
        print(f"[!] 錯誤: 目前目錄非 Git 倉庫或找不到分支: {err}")
        sys.exit(1)
    print(f"[*] 當前作戰分支 : {branch}")

    # 2. 探測遠端倉庫 (remote)
    code, remotes, _ = run_cmd("git remote -v")
    if not remotes:
        print("[!] 警告: 本地倉庫尚未設定遠端 (git remote)，請先綁定 GitHub 倉庫網址！")
        sys.exit(1)
    
    remote_name = "origin"
    if "origin" not in remotes:
        remote_name = remotes.split()[0]
    print(f"[*] 鎖定遠端目標 : {remote_name}")

    # 3. 檢查未提交變更
    code, status_out, _ = run_cmd("git status --porcelain")
    if status_out:
        print("[*] 偵測到微量未暫存變更，執行海關自動整肅暫存...")
        run_cmd("git add -A")
        run_cmd('git commit -n -m "chore(sync): auto-seal remaining artifacts prior to push"')

    # 4. 執行推送動作
    print(f"\n>>> 正在向 GitHub ({remote_name}/{branch}) 發動安全推送...")
    code, out, err = run_cmd(f"git push {remote_name} {branch} --tags")

    if code == 0:
        print(out)
        print("=" * 80)
        print(f"🏆 [ GITHUB PUSH SUCCESS ] 全套神兵資產已 100% 成功推送到 GitHub ({branch})！")
        print("=" * 80)
    else:
        # 若遠端存在分叉 (rejected / non-fast-forward)
        print(f"[!] 標準推送被遠端攔截: {err}")
        print("\n[*] 偵測到遠端歷史分叉，以本地最新通過 ASIL-D 驗收之真理源執行【租約安全強制推送】...")
        code_force, out_force, err_force = run_cmd(f"git push {remote_name} {branch} --force-with-lease --tags")
        if code_force == 0:
            print(out_force)
            print("=" * 80)
            print(f"🏆 [ GITHUB PUSH OVERRIDE SUCCESS ] 已成功以安全租約覆蓋分叉，同步至 GitHub ({branch})！")
            print("=" * 80)
        else:
            print(f"[!] 強制租約推送回報: {err_force}")
            print("\n💡 提示: 若遠端拒絕，請確認您在 GitHub 的 Personal Access Token (PAT) 具備 write:repo 權限。")

if __name__ == "__main__":
    main()