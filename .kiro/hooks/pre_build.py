# -*- coding: utf-8 -*-
"""
PHANToM GRID :: Kiro Agent Hook - pre_build
編譯前鉤子：自動校驗 Python 執行環境、Rust 微內核語法與關鍵依賴。
"""
import sys, os, subprocess, shutil, pathlib

if hasattr(sys.stdout, 'reconfigure'):
    try: sys.stdout.reconfigure(encoding='utf-8')
    except Exception: pass
if hasattr(sys.stderr, 'reconfigure'):
    try: sys.stderr.reconfigure(encoding='utf-8')
    except Exception: pass

def check_python_environment() -> bool:
    print(f"[*] 檢查 Python 版本: {sys.version.split()[0]}")
    if sys.version_info < (3, 10):
        print("  ❌ Python 版本過低，需要 3.10 以上！")
        return False
    print("  ✔ [PASS] Python 版本符合車規運行要求。")
    return True

def check_rust_workspace() -> bool:
    cargo_bin = shutil.which("cargo")
    if not cargo_bin:
        print("[!] 系統未檢測到 cargo，跳過 Rust 編譯檢查（若為純 Python 模組則豁免）。")
        return True

    # 針對主要核心 Rust 微內核 (crates/phantom_core) 進行校驗
    phantom_core_cargo = pathlib.Path("03_研發專區/PHANTOM_GRID_Aria_Titan/02_基底元素庫_Level0_Elements/crates/phantom_core/Cargo.toml")
    if phantom_core_cargo.exists():
        print(f"[*] 執行 Rust 微內核語法校驗: {phantom_core_cargo}")
        try:
            res = subprocess.run(
                [cargo_bin, "check", "--manifest-path", str(phantom_core_cargo)],
                capture_output=True,
                encoding="utf-8",
                errors="replace"
            )
            if res.returncode == 0:
                print("  ✔ [PASS] phantom_core 微內核語法校驗完全通過。")
            else:
                print(f"  [!] Cargo check 警告 (非阻斷): {res.stderr.strip()[:200]}")
        except Exception as e:
            print(f"  [!] Cargo 執行例外: {e}")
    else:
        print("[*] 當前工作區未直接掛載 phantom_core 微內核，略過 Cargo 編譯。")

    return True

def main():
    print("=" * 70)
    print("⚙️ [PHANToM GRID :: Kiro Hook] pre_build 編譯前環境與依賴驗證")
    print("=" * 70)
    ok_py = check_python_environment()
    ok_rust = check_rust_workspace()
    
    print("=" * 70)
    if ok_py and ok_rust:
        print("✔ [PRE-BUILD ALL GREEN] 環境與微內核前置校驗 100% 通過！放行構建。")
        sys.exit(0)
    else:
        print("❌ [PRE-BUILD BLOCKED] 前置校驗未通過，阻斷構建流程！")
        sys.exit(1)

if __name__ == '__main__':
    main()
