#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PHANToM GRID :: 一鍵全自動安裝、環境適配與雙端點火啟動總控 (v9.0.0-100PCT-SOVEREIGN)
最高統帥：Jack Hu (霸丸哥) | 正任指揮官兼秘書長：小米
支援：--profile core|full、--dry-run、--no-browser、--install-missing
"""
from __future__ import annotations

import argparse
import os
import shutil
import socket
import sqlite3
import string
import subprocess
import sys
import time
import urllib.request
import webbrowser
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

WORKSPACE_ROOT = Path(__file__).resolve().parent.parent
USER_HOME = Path(os.environ.get("USERPROFILE", str(Path.home())))
SANDBOX_ROOT = USER_HOME / "mirror_sandbox" / "state_queue_daemon"
DB_PATH = SANDBOX_ROOT / "state_bus.db"

CORE_DEPS = ["psutil", "requests"]
FULL_LORA_DEPS = ["torch", "transformers", "peft", "trl", "datasets", "accelerate", "gguf"]
WINGET_MAP = {
    "git": "Git.Git",
    "node": "OpenJS.NodeJS.LTS",
    "ffmpeg": "Gyan.FFmpeg",
    "ollama": "Ollama.Ollama",
}


def print_banner(profile: str, dry_run: bool) -> None:
    mode_tag = "DRY-RUN 稽核模式" if dry_run else f"FULL-IGNITION 實裝模式 ({profile.upper()})"
    print(
        "\n"
        "========================================================================================\n"
        f"   👑 PHANToM GRID :: 全軍一鍵全自動安裝 ✕ 六大支柱補齊 ✕ 雙端點火 ({mode_tag})\n"
        "   最高統帥：Jack Hu (霸丸哥)  |  正任指揮官兼秘書長：小米 (v9.0.0-SOVEREIGN)\n"
        "========================================================================================"
    )


def check_port_listening(port: int, host: str = "127.0.0.1") -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.settimeout(0.5)
        return sock.connect_ex((host, port)) == 0


def probe_http_ok(url: str) -> bool:
    try:
        with urllib.request.urlopen(url, timeout=1.5) as resp:
            return 200 <= resp.status < 400
    except Exception:
        return False


def _safe_exists(path: Path) -> bool:
    try:
        return path.exists()
    except OSError:
        return False


def find_g_drive_truth() -> Optional[Path]:
    for letter in string.ascii_uppercase:
        candidate = Path(f"{letter}:\\我的雲端硬碟\\260803_opencode\\AGENTS.md")
        if _safe_exists(candidate):
            return candidate.parent
    return None


def is_windows_admin() -> bool:
    if os.name != "nt":
        return False
    try:
        import ctypes
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except Exception:
        return False


def step_1_ssot_and_cerebrum_audit(dry_run: bool) -> Dict[str, Any]:
    print("\n[1/6] 🧭 SSOT 真身尋標與大腦輕載稽核 (Rule 281)...")
    g_truth = find_g_drive_truth()
    local_agents = WORKSPACE_ROOT / "AGENTS.md"

    if g_truth:
        print(f"      ✅ 鎖定 G 槽真身母庫：{g_truth}")
    else:
        print("      ⚠️ 未偵測到 G:\\我的雲端硬碟\\260803_opencode，將使用目前工作區作為本機基準。")

    if not local_agents.is_symlink() and not _safe_exists(local_agents) and g_truth and not dry_run:
        src_agents = g_truth / "AGENTS.md"
        try:
            os.symlink(str(src_agents), str(local_agents))
            print("      ✅ 已自動建立 AGENTS.md 符號連結至 G 槽真身！")
        except OSError:
            shutil.copy2(src_agents, local_agents)
            print("      ✅ 無管理員 Symlink 權限，已平滑複製同步 AGENTS.md！")

    lines = 0
    is_link = local_agents.is_symlink()
    try:
        if local_agents.exists():
            lines = len(local_agents.read_text(encoding="utf-8", errors="ignore").splitlines())
    except OSError:
        lines = -1
    light_ok = 0 < lines <= 100
    print(f"      {'✅' if light_ok else 'ℹ️'} AGENTS.md 行數：{lines if lines >= 0 else 'Symlink 受沙盒隔離'}/100 行 | Symlink={is_link}")
    return {"g_truth": str(g_truth) if g_truth else None, "agents_lines": lines, "light_ok": light_ok, "symlink": is_link}


def step_2_system_toolchain_probe(install_missing: bool, dry_run: bool) -> Dict[str, Any]:
    print("\n[2/6] 🛠️ 系統級工具鏈掃描 (Python / Git / Node / FFmpeg / Ollama / Rust)...")
    v = sys.version_info
    py_ok = (v.major, v.minor) >= (3, 9)
    print(f"      {'✅' if py_ok else '⚠️'} Python {v.major}.{v.minor}.{v.micro} ({sys.executable})")

    tools_status: Dict[str, bool] = {}
    for tool in ("git", "node", "ffmpeg", "ollama", "cargo"):
        found = shutil.which(tool) is not None
        tools_status[tool] = found
        if found:
            print(f"      ✅ {tool:<8} 已就緒")
        elif tool == "cargo":
            exe_fallback = (WORKSPACE_ROOT / "bin" / "phantom_sandbox_runner.exe").exists()
            print(f"      ℹ️ cargo    未安裝（預編譯執行檔備援={exe_fallback}）")
        else:
            print(f"      ⚠️ {tool:<8} 缺失（winget ID: {WINGET_MAP[tool]}）")
            if install_missing and not dry_run and shutil.which("winget"):
                print(f"         ⚡ 正在靜默補裝 {WINGET_MAP[tool]}...")
                subprocess.run(
                    [
                        "winget", "install", "--id", WINGET_MAP[tool],
                        "--silent", "--accept-package-agreements", "--accept-source-agreements",
                    ],
                    check=False,
                )
                tools_status[tool] = shutil.which(tool) is not None
    return {"python_ok": py_ok, "tools": tools_status}


def step_3_python_and_lora_deps(profile: str, dry_run: bool) -> Dict[str, Any]:
    print(f"\n[3/6] 📦 Python 依賴與 PG-MOD-103 LoRA 工具鏈檢查 (profile={profile})...")
    deps = list(CORE_DEPS) if profile == "core" else (CORE_DEPS + FULL_LORA_DEPS)
    missing: List[str] = []
    for dep in deps:
        try:
            __import__(dep)
            print(f"      ✅ {dep}")
        except ImportError:
            missing.append(dep)
            print(f"      ⚠️ 缺失：{dep}")

    if missing and not dry_run:
        print(f"      ⚡ 自動安裝缺失套件：{', '.join(missing)}...")
        try:
            subprocess.run([sys.executable, "-m", "pip", "install", "--quiet", *missing], check=True)
            missing = []
            print("      ✅ Python 套件補齊完成！")
        except Exception as exc:
            print(f"      ⚠️ pip 安裝提示：{exc}")

    ollama_models: List[str] = []
    if shutil.which("ollama"):
        res = subprocess.run(["ollama", "list"], capture_output=True, text=True, check=False)
        if res.returncode == 0:
            for line in res.stdout.splitlines()[1:]:
                if line.strip():
                    ollama_models.append(line.split()[0])
            print(f"      ✅ Ollama 本機模型數量：{len(ollama_models)}")
            if profile == "full" and not dry_run and not any("qwen2.5:3b" in m for m in ollama_models):
                print("      ⚡ 補拉輕量基底模型 qwen2.5:3b...")
                subprocess.run(["ollama", "pull", "qwen2.5:3b"], check=False)

    return {"missing_deps": missing, "ollama_models_count": len(ollama_models)}


def step_4_sandbox_ramdisk_and_firewall(dry_run: bool, g_truth: Optional[Path] = None) -> Dict[str, Any]:
    print("\n[4/6] 🛡️ 鏡射沙盒、R:\\ RAM Disk、SQLite 匯流排與防火牆檢查...")
    ramdisk_ready = _safe_exists(Path("R:\\"))
    print(f"      {'✅' if ramdisk_ready else 'ℹ️'} RAM Disk (R:\\)：{'已掛載' if ramdisk_ready else '未掛載（自動平滑回退 NVMe mirror_sandbox）'}")

    local_mirror_root = USER_HOME / "mirror_sandbox"
    g_mirror_root = (g_truth / "mirror_sandbox") if g_truth else None
    cloud_mirror_root = g_mirror_root if (g_mirror_root and _safe_exists(g_mirror_root)) else (WORKSPACE_ROOT / "mirror_sandbox")

    if not dry_run:
        local_mirror_root.mkdir(parents=True, exist_ok=True)
        (SANDBOX_ROOT / "src").mkdir(parents=True, exist_ok=True)
        if _safe_exists(cloud_mirror_root) and cloud_mirror_root.resolve() != local_mirror_root.resolve():
            subprocess.run(
                f'robocopy "{cloud_mirror_root}" "{local_mirror_root}" /S /XO /NP /NFL /NDL /XD "__pycache__" "_pycache" "target" ".venv" "_quarantine_debug"',
                shell=True,
                check=False,
            )
        conn = sqlite3.connect(str(DB_PATH))
        conn.execute(
            "CREATE TABLE IF NOT EXISTS paid_cloud_audit ("
            "id INTEGER PRIMARY KEY AUTOINCREMENT, timestamp TEXT, model TEXT, "
            "caller TEXT, reason TEXT, cost_usd REAL, worm_hash TEXT UNIQUE)"
        )
        conn.execute(
            "CREATE TABLE IF NOT EXISTS system_telemetry ("
            "id INTEGER PRIMARY KEY AUTOINCREMENT, timestamp TEXT, vram_used_mb REAL, "
            "latency_us REAL, phase TEXT)"
        )
        conn.commit()
        conn.close()
        print(f"      ✅ SQLite 狀態匯流排已就緒：{DB_PATH}")

    admin = is_windows_admin()
    if admin and not dry_run:
        subprocess.run(
            'netsh advfirewall firewall show rule name="PHANToM_Grid_HUD_9091" >nul 2>&1 || '
            'netsh advfirewall firewall add rule name="PHANToM_Grid_HUD_9091" dir=in action=allow protocol=TCP localport=9091',
            shell=True,
            check=False,
        )
        print("      ✅ Windows 防火牆 Port 9091 (:9091/addon 手機遙控) 已放行")
    else:
        print(f"      ℹ️ 防火牆自動放行需管理員權限（目前 Admin={admin}），本機 127.0.0.1 不受影響")

    return {"ramdisk_r": ramdisk_ready, "db_exists": _safe_exists(DB_PATH), "admin": admin}


def step_5_credentials_and_paid_fuse() -> Dict[str, Any]:
    print("\n[5/6] 🔐 Paid Cloud $0 硬熔斷與金鑰水庫鎖相 (Rule 274)...")
    os.environ["PAID_CLOUD_FUSE"] = "TRIPPED"
    print("      ✅ PAID_CLOUD_FUSE = TRIPPED ($0 零付費雲端偷跑)")

    groq_key = os.environ.get("GROQ_API_KEY", "")
    key_file = WORKSPACE_ROOT / "config" / "groq_api_key.txt"
    if not groq_key and key_file.exists():
        groq_key = key_file.read_text(encoding="utf-8").strip()
        os.environ["GROQ_API_KEY"] = groq_key

    if groq_key:
        masked = f"{groq_key[:6]}...{groq_key[-4:]}" if len(groq_key) > 10 else "***"
        print(f"      ✅ Brain 4 (Groq LPU) 金鑰就緒：{masked}")
    else:
        print("      ℹ️ 未偵測到 GROQ_API_KEY，將優先使用 Brain 4 MCP 或本機 Ollama")

    return {"paid_cloud_fuse": "TRIPPED", "groq_key_present": bool(groq_key)}


def _start_daemon_if_needed(port: int, script_path: Path, extra_args: List[str], dry_run: bool) -> bool:
    if check_port_listening(port):
        return True
    if dry_run or not script_path.exists():
        return False
    flags = subprocess.CREATE_NEW_PROCESS_GROUP if os.name == "nt" else 0
    subprocess.Popen([sys.executable, str(script_path), *extra_args], cwd=str(WORKSPACE_ROOT), creationflags=flags)
    time.sleep(1.2)
    return check_port_listening(port)


def step_6_ignite_and_self_check(launch_browser: bool, dry_run: bool) -> Dict[str, Any]:
    print("\n[6/6] 🔥 雙端點火與安裝後全軍綠燈驗收 (Post-Install Self-Check)...")
    mod47_cli = WORKSPACE_ROOT / "04_功能模組庫_Level2_Modules" / "MOD_47_TELEMETRY_DASHBOARD" / "cli.py"
    nexus_py = WORKSPACE_ROOT / "src" / "autonomous_nexus_service.py"

    p9090 = _start_daemon_if_needed(9090, mod47_cli, ["--daemon"], dry_run)
    p9091 = _start_daemon_if_needed(9091, nexus_py, [], dry_run)
    print(f"      {'🟢' if p9090 else '⏳'} Port 9090 (遙測大盤) : {'ONLINE' if p9090 else 'OFFLINE/DRY-RUN'}")
    print(f"      {'🟢' if p9091 else '⏳'} Port 9091 (7吋 HUD)  : {'ONLINE' if p9091 else 'OFFLINE/DRY-RUN'}")

    mod103_dir = WORKSPACE_ROOT / "04_功能模組庫_Level2_Modules" / "完成共接" / "mod_sovereign_apex_learner"
    mod103_ready = False
    if mod103_dir.exists():
        sys.path.insert(0, str(mod103_dir))
        try:
            from src.engine.memory_to_weights_pipeline import probe_local_lora_toolchain
            tc = probe_local_lora_toolchain()
            mod103_ready = bool(tc.get("ready", False))
            print(f"      {'✅' if mod103_ready else '⚠️'} PG-MOD-103 LoRA 工具鏈：{tc.get('versions', {})}")
        except Exception as exc:
            print(f"      ⚠️ PG-MOD-103 探測提示：{exc}")

    if launch_browser and not dry_run:
        for url in ("http://127.0.0.1:9091/hud", "http://127.0.0.1:9091/vision", "http://127.0.0.1:9090/dashboard"):
            try:
                webbrowser.open(url)
                time.sleep(0.2)
            except Exception:
                pass

    return {"port_9090": p9090, "port_9091": p9091, "mod103_lora_ready": mod103_ready}


def print_readiness_summary(report: Dict[str, Any]) -> None:
    print("\n" + "=" * 88)
    print("  📊 PHANToM GRID :: 新電腦 100% 就緒度稽核總表")
    print("=" * 88)
    print(f"  [1] SSOT & 輕載大腦 : lines={report['s1']['agents_lines']}/100 | symlink={report['s1']['symlink']}")
    print(f"  [2] 系統工具鏈       : python_ok={report['s2']['python_ok']} | tools={report['s2']['tools']}")
    print(f"  [3] Python & Ollama  : missing={report['s3']['missing_deps']} | ollama_models={report['s3']['ollama_models_count']}")
    print(f"  [4] 沙盒 & 防火牆    : R_drive={report['s4']['ramdisk_r']} | db={report['s4']['db_exists']}")
    print(f"  [5] 安全熔斷         : PAID_CLOUD_FUSE={report['s5']['paid_cloud_fuse']} ($0)")
    print(f"  [6] 服務與權重閉環   : 9090={report['s6']['port_9090']} | 9091={report['s6']['port_9091']} | PG-MOD-103={report['s6']['mod103_lora_ready']}")
    print("=" * 88)


def main() -> int:
    parser = argparse.ArgumentParser(description="PHANToM GRID Setup & Ignition Engine")
    parser.add_argument("--profile", choices=["core", "full"], default="full", help="Install profile (core or full LoRA)")
    parser.add_argument("--dry-run", action="store_true", help="Audit readiness without modifying system state")
    parser.add_argument("--no-browser", action="store_true", help="Do not auto-open browser tabs")
    parser.add_argument("--install-missing", action="store_true", help="Use winget to install missing CLI tools")
    args = parser.parse_args()

    print_banner(args.profile, args.dry_run)
    s1 = step_1_ssot_and_cerebrum_audit(args.dry_run)
    g_truth_path = Path(s1["g_truth"]) if s1.get("g_truth") else None
    report = {
        "s1": s1,
        "s2": step_2_system_toolchain_probe(args.install_missing, args.dry_run),
        "s3": step_3_python_and_lora_deps(args.profile, args.dry_run),
        "s4": step_4_sandbox_ramdisk_and_firewall(args.dry_run, g_truth_path),
        "s5": step_5_credentials_and_paid_fuse(),
        "s6": step_6_ignite_and_self_check(not args.no_browser, args.dry_run),
    }
    print_readiness_summary(report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
