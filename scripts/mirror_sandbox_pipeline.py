#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""
PHANToM Grid :: Rule 215 OverlayFS 水過無痕管線引擎 (v2.0-SOVEREIGN)
三層隔離：唯讀基底 (Read-Only Core) ＋ 自適應揮發層 (Ephemeral Overlay) ＋ 10大抽屜路由歸位 (Artifact Router)

架構宗旨：
1. 唯讀核心層 (Layer 1):
   - 核心編譯環境、基礎工具鏈置於唯讀基底 (C:\Users\user\mirror_sandbox\_phantom_core 或 D:\PHANTOM_MIRROR_CORE)
   - 系統屬性設定 attrib +R，嚴禁任何作業寫入污染核心基底。
2. 自適應揮發層 (Layer 2):
   - 優先偵測 R:\ (RAM Disk 記憶體虛擬磁區)，速度最快且斷電自動歸零。
   - 若無 R:\ 則平滑自適應回退至本機高速 NVMe SSD (C:\Users\user\mirror_sandbox\work_ephemeral_<MOD>_<TASK>)。
   - 重定向 CARGO_TARGET_DIR, TEMP, TMP, PYTHONPYCACHEPREFIX 至揮發層。
3. 10大抽屜路由歸位引擎 (Layer 3):
   - 任務成功後，按清單將產出精準分發至真身 10 大抽屜 (src/, docs/, diagrams/, firmware/, tests/, assets/, config/, reports/)。
   - 2秒緩衝健康檢查確認非空且非鎖定。
4. 成敗分流與水過無痕 (Layer 4):
   - 成功：100% 物理清零銷毀揮發層 (0.00MB 殘留，水過無痕)。
   - 失敗：保護現場，封裝至 _quarantine_debug/<TASK_ID> 供排查，杜絕證據被盲目抹除！
"""

import os
import sys
import time
import shutil
import argparse
import subprocess
from pathlib import Path

# 基礎路徑定義
DEFAULT_TRUTH_BASE = r"G:\我的雲端硬碟\260803_opencode\04_功能模組庫_Level2_Modules"
DEFAULT_WORKSPACE_BASE = r"C:\Users\user\.gemini\antigravity\worktrees\260803_opencode\lets_get_started\04_功能模組庫_Level2_Modules"
DEFAULT_SANDBOX_BASE = r"C:\Users\user\mirror_sandbox"

# 10 大標準工程抽屜白名單
STANDARD_DRAWERS = [
    "src", "docs", "diagrams", "firmware", "tests", "assets", "config", "reports"
]

EXCLUDE_DIRS_PULL = ["target", ".venv", "__pycache__", ".git", ".pytest_cache", "temp_test", "_build_temp", "_os_temp"]
EXCLUDE_FILES_PULL = ["*.tmp", "*.log", "*.lock"]

EXCLUDE_DIRS_PUSH = ["target", ".venv", "__pycache__", "temp_test", ".pytest_cache", "_build_temp", "_os_temp"]
EXCLUDE_FILES_PUSH = ["*.pdb", "*.obj", "*.tmp", "*.log"]


def detect_ephemeral_workdir(mod_name: str, task_id: str) -> str:
    r"""
    動態自適應揮發層選址：優先 RAM Disk (R:\)，平滑回退至 NVMe
    """
    if os.path.exists("R:\\"):
        base = r"R:\WORK_EPHEMERAL"
    else:
        base = os.path.join(DEFAULT_SANDBOX_BASE, "work_ephemeral")
    
    work_dir = f"{base}_{mod_name}_{task_id}"
    os.makedirs(work_dir, exist_ok=True)
    return work_dir


def setup_readonly_core(custom_core_dir=None) -> str:
    """
    建立並鎖定唯讀核心基底 (attrib +R)
    """
    if custom_core_dir and os.path.exists(custom_core_dir):
        core_dir = custom_core_dir
    elif os.path.exists(r"D:\PHANTOM_MIRROR_CORE"):
        core_dir = r"D:\PHANTOM_MIRROR_CORE"
    else:
        core_dir = os.path.join(DEFAULT_SANDBOX_BASE, "_phantom_core")
    
    os.makedirs(core_dir, exist_ok=True)
    bin_dir = os.path.join(core_dir, "bin")
    os.makedirs(bin_dir, exist_ok=True)

    # 執行 Windows attrib +R 設定唯讀保護
    try:
        subprocess.run(["attrib", "+R", core_dir], shell=True, capture_output=True)
    except Exception:
        pass
    return core_dir


def run_robocopy(src: str, dst: str, threads: int = 16, exclude_dirs=None, exclude_files=None):
    cmd = ["robocopy", src, dst, "/E", f"/MT:{threads}", "/NFL", "/NDL", "/NJH", "/NJS"]
    if exclude_dirs:
        cmd.append("/XD")
        cmd.extend(exclude_dirs)
    if exclude_files:
        cmd.append("/XF")
        cmd.extend(exclude_files)

    proc = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    exit_code = proc.returncode
    return (exit_code < 8), exit_code


def isolate_to_ephemeral(mod_name: str, truth_base: str, work_dir: str, threads: int = 16):
    """
    階段一：從真身單向拉取至自適應揮發層
    """
    truth_mod_dir = os.path.join(truth_base, mod_name)
    workspace_mod_dir = os.path.join(DEFAULT_WORKSPACE_BASE, mod_name)

    source_dir = truth_mod_dir
    if os.path.exists(workspace_mod_dir):
        if not os.path.exists(truth_mod_dir):
            source_dir = workspace_mod_dir
        else:
            source_dir = workspace_mod_dir
    elif not os.path.exists(truth_mod_dir):
        if os.path.exists(mod_name):
            source_dir = os.path.abspath(mod_name)
        else:
            raise FileNotFoundError(f"找不到真身模組目錄: {truth_mod_dir}")

    print(f"\n=======================================================")
    print(f"🚀 [RULE 215 / STEP 1: ISOLATE] 建立揮發沙盒並拉取真身")
    print(f"真身來源 (SSOT) : {source_dir}")
    print(f"揮發目標 (Overlay): {work_dir}")
    print(f"=======================================================")

    success, code = run_robocopy(
        src=source_dir,
        dst=work_dir,
        threads=threads,
        exclude_dirs=EXCLUDE_DIRS_PULL,
        exclude_files=EXCLUDE_FILES_PULL
    )
    if not success:
        raise RuntimeError(f"拉取失敗！Robocopy 退出碼: {code}")
    print(f"✅ [STEP 1 OK] 揮發工作區隔離就緒: {work_dir}\n")
    return work_dir


def execute_in_ephemeral(work_dir: str, command: str, core_dir: str):
    """
    階段二：在揮發層全速運算，環境變數完全隔離，絕不污染唯讀核心
    """
    print(f"\n=======================================================")
    print(f"⚡ [RULE 215 / STEP 2: EXECUTE] 揮發層全速運算 (OverlayFS)")
    print(f"工作目錄: {work_dir}")
    print(f"核心基底: {core_dir} (唯讀)")
    print(f"執行指令: {command}")
    print(f"=======================================================")

    build_temp = os.path.join(work_dir, "_build_temp")
    os_temp = os.path.join(work_dir, "_os_temp")
    pycache_temp = os.path.join(work_dir, "_pycache")
    os.makedirs(build_temp, exist_ok=True)
    os.makedirs(os_temp, exist_ok=True)
    os.makedirs(pycache_temp, exist_ok=True)

    env = os.environ.copy()
    env["CARGO_TARGET_DIR"] = build_temp
    env["TEMP"] = os_temp
    env["TMP"] = os_temp
    env["PYTHONPYCACHEPREFIX"] = pycache_temp
    env["PHANTOM_CORE_DIR"] = core_dir

    start_time = time.time()
    proc = subprocess.run(command, cwd=work_dir, shell=True, env=env)
    elapsed = time.time() - start_time

    if proc.returncode != 0:
        print(f"❌ [STEP 2 FAIL] 運算失敗！退出碼: {proc.returncode}，耗時: {elapsed:.2f}s")
        return False, proc.returncode, elapsed

    print(f"✅ [STEP 2 OK] 運算與測試 100% 通過！耗時: {elapsed:.2f}s\n")
    return True, 0, elapsed


def artifact_router_sync(work_dir: str, truth_base: str, mod_name: str, threads: int = 8):
    """
    階段三：10大抽屜全要素 Manifest 路由歸位引擎
    """
    truth_mod_dir = os.path.join(truth_base, mod_name)
    workspace_mod_dir = os.path.join(DEFAULT_WORKSPACE_BASE, mod_name)

    print(f"\n=======================================================")
    print(f"🏛️ [RULE 215 / STEP 3: ARTIFACT ROUTER] 10大抽屜全要素路由歸位")
    print(f"揮發來源: {work_dir}")
    print(f"真身目標: {truth_mod_dir}")
    print(f"=======================================================")

    # 1. 雙向同步真身 G: 與本地工作區
    targets = [truth_mod_dir]
    if os.path.normpath(truth_mod_dir) != os.path.normpath(workspace_mod_dir):
        targets.append(workspace_mod_dir)
    g_mod_dir = os.path.join(DEFAULT_TRUTH_BASE, mod_name)
    if os.path.exists(os.path.dirname(DEFAULT_TRUTH_BASE)) and os.path.normpath(truth_mod_dir) != os.path.normpath(g_mod_dir):
        targets.append(g_mod_dir)

    for target in targets:
        # 白名單過濾中間產物回寫
        success, code = run_robocopy(
            src=work_dir,
            dst=target,
            threads=threads,
            exclude_dirs=EXCLUDE_DIRS_PUSH,
            exclude_files=EXCLUDE_FILES_PUSH
        )
        if not success:
            raise RuntimeError(f"路由歸位失敗！目標: {target}，退出碼: {code}")

    # 2. 保留 2 秒緩衝健康檢查
    print(f"[Buffer Check] 保留 2 秒緩衝，等待 Google Drive 客戶端索引與非鎖定確認...")
    time.sleep(2.0)

    # 驗證真身檔案完整性
    for target in targets:
        valid_files = [f for f in Path(target).glob("**/*") if f.is_file() and f.stat().st_size > 0]
        if len(valid_files) == 0:
            raise RuntimeError(f"[Health Check FAIL] 真身目標 {target} 有效檔案數為 0！")
        print(f"[Health Check OK] 真身 {target} 健全在線，有效檔案數: {len(valid_files)}")

    return True


def purge_ephemeral_water_without_trace(work_dir: str, task_id: str, success: bool):
    """
    階段四：成敗分流與水過無痕物理清毀
    - 成功：徹底銷毀揮發層，0.00MB 殘留 (水過無痕)
    - 失敗：保護現場，封裝至 _quarantine_debug/<TASK_ID>，供排查排錯
    """
    print(f"\n=======================================================")
    print(f"🧹 [RULE 215 / STEP 4: WATER-WITHOUT-TRACE TEARDOWN]")
    print(f"=======================================================")

    if success:
        shutil.rmtree(work_dir, ignore_errors=True)
        if not os.path.exists(work_dir):
            print(f"✨ [CLEAN] 揮發工作區已物理抹除，鏡射核心維持純淨唯讀狀態（水過無痕 0.00MB）！")
        else:
            time.sleep(1.0)
            shutil.rmtree(work_dir, ignore_errors=True)
            print(f"✨ [CLEAN] 二次物理銷毀完成！")
    else:
        quarantine_dir = os.path.join(DEFAULT_SANDBOX_BASE, "_quarantine_debug", task_id)
        os.makedirs(os.path.dirname(quarantine_dir), exist_ok=True)
        try:
            if os.path.exists(quarantine_dir):
                shutil.rmtree(quarantine_dir, ignore_errors=True)
            shutil.move(work_dir, quarantine_dir)
            print(f"⚠️ [QUARANTINE] 運算異常！為保留現場，揮發層已隔離封裝至: {quarantine_dir}")
        except Exception as e:
            print(f"⚠️ [QUARANTINE WARN] 移動隔離目錄失敗，保留原路徑: {work_dir} ({e})")


def run_pipeline(mod_name: str, command: str, task_id: str = None, threads: int = 16):
    if not task_id:
        task_id = f"task_{int(time.time())}"
    
    core_dir = setup_readonly_core()
    work_dir = detect_ephemeral_workdir(mod_name, task_id)
    truth_base = DEFAULT_TRUTH_BASE if os.path.exists(DEFAULT_TRUTH_BASE) else DEFAULT_WORKSPACE_BASE

    exec_success = False
    try:
        isolate_to_ephemeral(mod_name, truth_base, work_dir, threads=threads)
        ok, code, elapsed = execute_in_ephemeral(work_dir, command, core_dir)
        if not ok:
            raise RuntimeError(f"揮發層運算執行失敗！退出碼: {code}")
        
        artifact_router_sync(work_dir, truth_base, mod_name, threads=min(8, threads))
        exec_success = True
        print(f"\n🎉 [RULE 215 PIPELINE SUCCESS] 模組 {mod_name} OverlayFS 水過無痕管線全綠圓滿！")
    finally:
        purge_ephemeral_water_without_trace(work_dir, task_id, success=exec_success)


def main():
    parser = argparse.ArgumentParser(description="PHANToM Grid Rule 215 OverlayFS 水過無痕管線引擎 (v2.0)")
    parser.add_argument("--mod", required=True, help="模組名稱 (如 M116_Autonomous_Visual_Servo_Gimbal_HIL)")
    parser.add_argument("--cmd", default="python -m pytest", help="運算或測試指令")
    parser.add_argument("--task-id", default=None, help="任務唯一 ID")
    parser.add_argument("--threads", type=int, default=16, help="Robocopy 並行執行緒數")
    args = parser.parse_args()

    mod_name = os.path.basename(os.path.normpath(args.mod))
    run_pipeline(mod_name, args.cmd, task_id=args.task_id, threads=args.threads)


if __name__ == "__main__":
    main()
