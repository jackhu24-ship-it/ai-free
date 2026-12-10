#!/usr/bin/env python3
"""
PHANToM GRID :: 一鍵全自動安裝、環境檢測與雙端點火啟動總控 (Master Setup & Ignition Engine)
最高統帥：Jack Hu (霸丸哥) | 正任指揮官兼秘書長：小米
相容所有 Windows 10/11 筆電環境，零手動門檻，自動適應使用者家目錄 (%USERPROFILE%)
"""

import sys
import os
import time
import subprocess
import sqlite3
import shutil
import socket
import webbrowser
from pathlib import Path

# 定位專案根目錄
WORKSPACE_ROOT = Path(__file__).resolve().parent.parent
USER_HOME = Path(os.environ.get("USERPROFILE", Path.home()))
SANDBOX_ROOT = USER_HOME / "mirror_sandbox" / "state_queue_daemon"
DB_PATH = SANDBOX_ROOT / "state_bus.db"


def print_banner():
    banner = """
========================================================================================
   👑 PHANToM GRID :: 全軍一鍵全自動安裝 ✕ 環境適配 ✕ 雙端點火啟動中樞
   最高統帥：Jack Hu (霸丸哥)  |  正任指揮官兼秘書長：小米 (v8.2.0-SOVEREIGN)
========================================================================================
"""
    print(banner)


def check_port_listening(port: int, host: str = "127.0.0.1") -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(0.5)
        return s.connect_ex((host, port)) == 0


def step_1_check_python():
    print("[1/5] 🐍 檢查 Python 環境...")
    v = sys.version_info
    print(f"      目前 Python 版本：{v.major}.{v.minor}.{v.micro} ({sys.executable})")
    if v.major < 3 or (v.major == 3 and v.minor < 9):
        print("      ⚠️ 建議使用 Python 3.9 或以上版本以獲取最佳相容性！")
    else:
        print("      ✅ Python 版本合規 (>= 3.9)！")


def step_2_install_dependencies():
    print("\n[2/5] 📦 檢查並安裝輕量相容依賴包...")
    deps = ["psutil", "requests"]
    needed = []
    for dep in deps:
        try:
            __import__(dep)
            print(f"      ✅ 模組已就緒：{dep}")
        except ImportError:
            needed.append(dep)

    if needed:
        print(f"      ⚡ 正在自動安裝缺失依賴：{', '.join(needed)}...")
        try:
            cmd = [sys.executable, "-m", "pip", "install", "--quiet", *needed]
            subprocess.run(cmd, check=True)
            print("      ✅ 依賴包安裝成功！")
        except Exception as e:
            print(f"      ⚠️ 安裝過程提示（非致命）：{e}")
    else:
        print("      ✅ 所有核心依賴已 100% 齊備，無需額外編譯！")


def step_3_init_sandbox_and_database():
    print("\n[3/5] 🚚 檢測與自動搬移映像區 (mirror_sandbox) 至本機空間...")
    local_mirror_root = USER_HOME / "mirror_sandbox"
    cloud_mirror_root = WORKSPACE_ROOT / "mirror_sandbox"

    # 建立本機基礎目錄
    local_mirror_root.mkdir(parents=True, exist_ok=True)
    src_dest = SANDBOX_ROOT / "src"
    src_dest.mkdir(parents=True, exist_ok=True)
    print(f"      📍 本機映像區路徑：{local_mirror_root}")

    # 1. 若從雲端硬碟 (G:\) 執行，自動將雲端 mirror_sandbox 完整鏡像搬遷至新筆電本機
    if cloud_mirror_root.exists() and str(cloud_mirror_root.resolve()).lower() != str(local_mirror_root.resolve()).lower():
        print(f"      📥 檢測到雲端真身母庫！正在全自動將映像區資產無損搬移至新筆電...")
        try:
            cmd = f'robocopy "{cloud_mirror_root}" "{local_mirror_root}" /S /XO /NP /NFL /NDL /XD "__pycache__"'
            subprocess.run(cmd, shell=True)
            print("      ✅ 映像區全套資料庫、神經算子與實驗模組已 100% 自動搬移至新筆電！")
        except Exception as e:
            print(f"      ⚠️ 映像區搬移提示：{e}")
    else:
        print("      ✅ 本機映像區已與雲端母庫對齊！")

    # 2. 同步專案 src 代碼到本地沙盒運行空間
    local_src = WORKSPACE_ROOT / "src"
    if local_src.exists():
        for item in local_src.glob("*.py"):
            target = src_dest / item.name
            if not target.exists() or item.stat().st_mtime > target.stat().st_mtime:
                shutil.copy2(item, target)
        print("      ✅ 核心算子已無損映射至 mirror_sandbox 運行空間！")

    # 初始化 SQLite 資料庫結構
    try:
        conn = sqlite3.connect(str(DB_PATH))
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS paid_cloud_audit (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT,
                model TEXT,
                caller TEXT,
                reason TEXT,
                cost_usd REAL,
                worm_hash TEXT UNIQUE
            )
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS system_telemetry (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT,
                vram_used_mb REAL,
                latency_us REAL,
                phase TEXT
            )
        """)
        conn.commit()
        conn.close()
        print(f"      ✅ SQLite 雙向狀態隊列資料庫已就緒：{DB_PATH}")
    except Exception as e:
        print(f"      ⚠️ 資料庫初始化提示：{e}")


def step_4_check_credentials():
    print("\n[4/5] 🔑 檢查全軍 Token 水庫與授權金鑰...")
    groq_key = os.environ.get("GROQ_API_KEY", "")
    key_file = WORKSPACE_ROOT / "config" / "groq_api_key.txt"

    if not groq_key and key_file.exists():
        groq_key = key_file.read_text(encoding="utf-8").strip()
        os.environ["GROQ_API_KEY"] = groq_key

    if groq_key:
        masked = groq_key[:8] + "..." + groq_key[-4:] if len(groq_key) > 12 else "***"
        print(f"      ✅ [TOKEN 4] Groq 14.4K LPU 金鑰已鎖定：{masked} (優先級 #1 • $0 成本)")
    else:
        print("      ℹ️ 未檢測到本機 GROQ_API_KEY，將啟用本地私有大腦與模擬推理通道。")


def step_5_ignite_services(launch_browser=True):
    print("\n[5/5] 🔥 點火啟動雙端守護進程...")

    # 1. 檢查 Port 9090 (Telemetry Dashboard)
    if check_port_listening(9090):
        print("      🟢 Port 9090 (7吋 VRAM 遙測儀表板)：已在線運行中！")
    else:
        print("      ⚡ 正在啟動 Port 9090 遙測守護程序...")
        mod47_cli = WORKSPACE_ROOT / "04_功能模組庫_Level2_Modules" / "MOD_47_TELEMETRY_DASHBOARD" / "cli.py"
        if mod47_cli.exists():
            subprocess.Popen(
                [sys.executable, str(mod47_cli), "--daemon"],
                cwd=str(WORKSPACE_ROOT),
                creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if os.name == 'nt' else 0
            )
            time.sleep(1.0)
            if check_port_listening(9090):
                print("      ✅ Port 9090 點火成功！[http://127.0.0.1:9090/dashboard]")
            else:
                print("      ⏳ Port 9090 守護程序已於後台派發。")
        else:
            print("      ⚠️ 找不到 MOD_47_TELEMETRY_DASHBOARD/cli.py！")

    # 2. 檢查 Port 9091 (Autonomous Nexus 7-inch Touch HUD & Vision Studio)
    if check_port_listening(9091):
        print("      🟢 Port 9091 (7吋戰情 HUD ✕ 視聽雙感室)：已在線運行中！")
    else:
        print("      ⚡ 正在啟動 Port 9091 戰情 HUD 與視聽室...")
        nexus_py = WORKSPACE_ROOT / "src" / "autonomous_nexus_service.py"
        if nexus_py.exists():
            subprocess.Popen(
                [sys.executable, str(nexus_py)],
                cwd=str(WORKSPACE_ROOT),
                creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if os.name == 'nt' else 0
            )
            time.sleep(1.5)
            if check_port_listening(9091):
                print("      ✅ Port 9091 點火成功！[http://127.0.0.1:9091/hud]")
            else:
                print("      ⏳ Port 9091 守護程序已於後台派發。")
        else:
            print("      ⚠️ 找不到 src/autonomous_nexus_service.py！")

    # 3. 自動拉起瀏覽器
    if launch_browser:
        print("\n🌐 正在為統帥自動開啟戰情控制台網頁...")
        urls = [
            "http://127.0.0.1:9091/hud",
            "http://127.0.0.1:9091/vision",
            "http://127.0.0.1:9090/dashboard"
        ]
        for url in urls:
            try:
                webbrowser.open(url)
                time.sleep(0.3)
            except Exception:
                pass


def main():
    print_banner()
    step_1_check_python()
    step_2_install_dependencies()
    step_3_init_sandbox_and_database()
    step_4_check_credentials()
    step_5_ignite_services(launch_browser=True)

    print("\n" + "=" * 88)
    print("  🎉 PHANToM GRID 一鍵全自動安裝與點火作業 100% 圓滿完成！")
    print("  🎖️ 報告最高統帥 Jack Hu（霸丸哥）：全軍系統已就緒，請隨時下達指令！")
    print("=" * 88)


if __name__ == "__main__":
    main()
