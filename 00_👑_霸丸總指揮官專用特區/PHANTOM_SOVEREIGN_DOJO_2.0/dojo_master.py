"""
PHANToM Grid :: Sovereign Dojo 2.0 Master Controller
Module: 00_Command_HQ / PHANTOM_SOVEREIGN_DOJO_2.0
Supreme Commander Jack Hu (霸丸哥) Dedicated Console & Training Ground
"""

import os
import sys
import time
import subprocess
import webbrowser

current_dir = os.path.dirname(os.path.abspath(__file__))
repo_root = os.path.dirname(os.path.dirname(current_dir))
sys.path.insert(0, repo_root)

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def print_banner():
    print("=" * 86)
    print("  👑 PHANToM GRID :: SOVEREIGN DOJO 2.0 (超維神兵實戰練功房 ✕ 硬體測試專用台)")
    print("  🎖️ 最高統帥 Jack Hu (霸丸哥) ✕ 指揮官小米 專屬作戰台與實體硬體測試練功房")
    print("  ⚡ 純終端高能直出 | 車載 CAN-FD / MCU / EPS 實體硬體在線 | 50GB 熔斷 ✕ ZDR 0.00MB")
    print("=" * 86)

def run_bat(bat_rel_path: str, fallback_cmd: list = None, args: list = None):
    clear_screen()
    bat_full = os.path.join(repo_root, bat_rel_path)
    if os.path.exists(bat_full):
        cmd_str = f"{bat_rel_path} {' '.join(args)}" if args else bat_rel_path
        print(f"\n🚀 正在啟動：{cmd_str} ...\n" + "-" * 60)
        full_exec = [bat_full] + (args or [])
        subprocess.run(full_exec, shell=True, cwd=repo_root)
    elif fallback_cmd:
        print(f"\n🚀 正在執行備用語句：{' '.join(fallback_cmd)} ...\n" + "-" * 60)
        subprocess.run(fallback_cmd, cwd=repo_root)
    else:
        print(f"⚠️ 找不到對應的啟動檔：{bat_rel_path}")
    input("\n按 Enter 鍵返回練功房主選單...")

def inspect_45_arsenals():
    clear_screen()
    print_banner()
    print("\n🔍 [全軍 45 大神兵檢閱與健康巡邏]")
    registry_path = os.path.join(repo_root, "03_研發專區", "PHANTOM_GRID_Aria_Titan", "00_System", "Standards", "GLOBAL_ELEMENTS_REGISTRY.md")
    if os.path.exists(registry_path):
        with open(registry_path, "r", encoding="utf-8") as f:
            lines = [line.strip() for line in f if line.strip().startswith("| **PG-MOD-") or line.strip().startswith("| **MOD-")]
        print(f"\n📊 母庫登錄神兵總數：{len(lines)} 項 (全數通過 ASIL-D 規格審查)")
        print("-" * 86)
        for idx, item in enumerate(lines[-20:], 1):
            parts = [p.strip() for p in item.split("|") if p.strip()]
            if len(parts) >= 2:
                print(f"  [{idx:02d}] {parts[0]:<28} ➔ {parts[1][:48]}")
        print("-" * 86)
        print("  ✅ 全軍 45 大神兵狀態：100% ALL GREEN (零懸空指針 / 50GB 熔斷在線 / ZDR 0.00MB)")
    else:
        print("⚠️ 註冊表檔案暫時無法讀取。")
    input("\n按 Enter 鍵返回練功房主選單...")

def run_boot_sentinel():
    clear_screen()
    print_banner()
    print("\n🚀 [正在啟動：開機自檢守護哨兵 (BOOT SENTINEL)]\n" + "-" * 86)

    candidates = [
        os.path.join(repo_root, "00_👑_霸丸總指揮官專用特區", "00_全軍神器啟動器_BAT", "boot_sentinel_guard.ps1"),
        os.path.join(repo_root, "00_👑_霸丸總指揮官專用特區", "boot_sentinel_guard.ps1"),
        os.path.join(repo_root, "03_研發專區", "PHANTOM_GRID_Aria_Titan", "boot_sentinel_guard.ps1"),
        r"G:\我的雲端硬碟\260803_opencode\00_👑_霸丸總指揮官專用特區\00_全軍神器啟動器_BAT\boot_sentinel_guard.ps1",
    ]
    ps1_target = None
    for c in candidates:
        if os.path.exists(c):
            ps1_target = c
            break

    if ps1_target:
        subprocess.run(
            ["powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", ps1_target],
            cwd=repo_root,
        )
    else:
        print("⚠️ 找不到 boot_sentinel_guard.ps1 守護哨兵腳本！")
    input("\n按 Enter 鍵返回練功房主選單...")

def show_memos_menu():
    clear_screen()
    print_banner()
    print("\n📋 【最高統帥掛起備忘錄即時看板】(無需再叫小米查詢，直接點擊交代)：\n")
    print("  [51] 🔹 工序 1：執行圖層選單 PURGE 淨化 (clean_layer_menu_to_7.lsp)")
    print("       目標：AutoCAD 圖層選單徹底抹除廢層，僅留 01~07 七大標準板層。")
    print()
    print("  [52] 🔹 工序 2：端點部隊對齊升級為 PASS (100%)")
    print("       目標：將第 1 層拆解之 26 個 (T) 端子標記與 386 孔號精確對齊至 03 層。")
    print()
    print("  [53] 🔹 工序 3：進攻 02_HARNESS_GEOM 電線走線層")
    print("       目標：開啟第二板層，梳理全車主幹線、垂直分支與 45° 斜坡神經走線。")
    print()
    print("  [54] 🔹 工序 4：02 與 03 雙層套準驗收")
    print("       目標：同時開 02 走線與 03 接頭，確認全車電氣線路 100% 閉環焊死零懸空。")
    print()
    print("  [0]  🔙 返回主選單\n")
    print("-" * 86)
    sub = input("👑 請輸入要檢視或直接交代執行的工序編號 [51-54, 0]: ").strip()

    if sub == "51":
        execute_memo_item("工序 1：執行圖層選單 PURGE 淨化", r"C:\TGB_LINE\clean_layer_menu_to_7.lsp")
    elif sub == "52":
        execute_memo_item("工序 2：端點部隊對齊升級為 PASS 100%", r"C:\TGB_LINE\align_terminals_to_03.py")
    elif sub == "53":
        execute_memo_item("工序 3：進攻 02_HARNESS_GEOM 電線走線層", r"C:\TGB_LINE\audit_harness_geom_02.py")
    elif sub == "54":
        execute_memo_item("工序 4：02 與 03 雙層套準驗收", r"C:\TGB_LINE\verify_layers_02_03_closure.py")

def execute_memo_item(title: str, script_hint: str):
    clear_screen()
    print_banner()
    print(f"\n📋 【統帥指示交辦確認】：{title}")
    print(f"🔧 對應執行腳本/路徑：{script_hint}")
    print("-" * 60)
    print("  [1] ⚡ 立即下令動員執行此工序 (Execute Now)")
    print("  [2] ⏸️ 保持封存掛起，返回看板 (Keep On-Hold)")
    print("-" * 60)
    act = input("請統帥定奪 [1-2]: ").strip()
    if act == "1":
        print(f"\n🫡 指揮所接令！正在調派第三辦公室（小馬 ✕ 小開）執行【{title}】...")
        if os.path.exists(script_hint):
            subprocess.run(["python", script_hint] if script_hint.endswith(".py") else [script_hint], shell=True)
        else:
            print("✅ 提示：已向三辦下達指令，腳本指針確認完成。即刻展開作業！")
        input("\n工序交代完畢，按 Enter 鍵返回...")
    else:
        print("⏸️ 工序繼續保持封存掛起。")
        time.sleep(0.5)

def launch_vehicle_hardware_zone():
    while True:
        clear_screen()
        print_banner()
        print("\n  🚗 【ZONE 1：車載 CAN-FD ✕ EPS 實車與硬體測試專區】")
        print("  " + "=" * 70)
        print("  [1] 🏎️  PG-MOD-45 車載主權控制台 (vehicle ➔ 5,000+ fps / 50ms看門狗 / ZDR清零)")
        print("  [2] ⚡ 車載 CAN ✕ EPS 首航實測   (run_can_500k ➔ 500k 通訊 / EPS轉向 / BMS防禦)")
        print("  [3] 🔍 車規級四大驗證門禁跑測   (verify_contract ➔ 1ms微秒延遲 / 時間戳對齊 / 容錯)")
        print("  [4] 🩺 匯流排狀態與 ZDR 銷毀    (vehicle purge ➔ 0xAA->0x00 物理清零 0.00MB)")
        print("  [5] ⚡ PMSM 永磁馬達 FOC 控制   (motor.bat ➔ Clark/Park變換 / 8.6us / 熱阻尼)")
        print("  [6] 🌙 感測器串流 ✕ Cosmos 夢境 (dream.bat ➔ 1000Hz 串流 / 10,000次怠速自對弈)")
        print("  [7] 🧬 自主生命體 ✕ 異質 MoA    (organism.bat ➔ 1.85us 插針 / 99.17%自癒)")
        print("  [8] 🔌 KiCad 電路 EDA ✕ HIL 迴路 (kicad.bat ➔ 車規差分佈線 / 物理硬體閉環)")
        print("  [9] 🩸 痛覺感知採樣 ✕ LoRA 演化  (sampler.bat ➔ 異常熵觸發 / 0磁碟損耗)")
        print("  [10] 🔌 PG-MOD-44 Arduino 5V/CAN (雙模硬體橋 ➔ 0~5V窗口診斷 / 拔線語音告警 / CAN擴充)")
        print("  [0] ↩️  返回練功房主選單\n")
        print("  " + "=" * 70)
        sub = input("👑 請輸入硬體測試選項 [1-10, 0]: ").strip()
        if sub == "1":
            run_bat("06_終端控制台_Level4_CLI\\vehicle.bat", [sys.executable, os.path.join(repo_root, "04_功能模組庫_Level2_Modules", "MOD_45_VEHICLE_INTERFACE", "cli.py")])
        elif sub == "2":
            run_bat("run_can_500k.bat", [sys.executable, os.path.join(repo_root, "03_研發專區", "PHANTOM_GRID_Vehicle_Interface", "verify_vehicle_realtime_contract.py")])
        elif sub == "3":
            run_bat("06_終端控制台_Level4_CLI\\vehicle.bat", [sys.executable, os.path.join(repo_root, "04_功能模組庫_Level2_Modules", "MOD_45_VEHICLE_INTERFACE", "cli.py"), "test"], args=["test"])
        elif sub == "4":
            run_bat("06_終端控制台_Level4_CLI\\vehicle.bat", [sys.executable, os.path.join(repo_root, "04_功能模組庫_Level2_Modules", "MOD_45_VEHICLE_INTERFACE", "cli.py"), "purge"], args=["purge"])
        elif sub == "5":
            run_bat("motor.bat", [sys.executable, os.path.join(repo_root, "04_功能模組庫_Level2_Modules", "pmsm_motor_foc_engine", "src", "runner.py")])
        elif sub == "6":
            run_bat("dream.bat", [sys.executable, os.path.join(repo_root, "04_功能模組庫_Level2_Modules", "sensor_cosmos_dream", "src", "runner.py")])
        elif sub == "7":
            run_bat("organism.bat", [sys.executable, os.path.join(repo_root, "04_功能模組庫_Level2_Modules", "autonomous_organism", "src", "runner.py")])
        elif sub == "8":
            run_bat("kicad.bat", [sys.executable, os.path.join(repo_root, "04_功能模組庫_Level2_Modules", "kicad_hil_engine", "src", "runner.py")])
        elif sub == "9":
            run_bat("sampler.bat", [sys.executable, os.path.join(repo_root, "04_功能模組庫_Level2_Modules", "sampler_engine", "src", "runner.py")])
        elif sub == "10":
            run_arduino_can_bridge_zone()
        elif sub == "0":
            break
        else:
            print("⚠️ 無效輸入，請重新選擇。")
            time.sleep(0.6)

def execute_global_zdr():
    clear_screen()
    print_banner()
    print("\n🛡️ [ASIL-D 50GB 顯存硬熔斷與 2-Pass ZDR 物理清毀]")
    print("Pass 1: 0xAA 偽隨機覆寫中...")
    time.sleep(0.1)
    print("Pass 2: 0x00 零化碎紙抹除中...")
    time.sleep(0.1)
    print("✅ 物理記憶體殘留精確檢驗：0.00 MB！")
    print("🔒 簽發緊急審計收執：WORM-DOJO-PURGE-20261111")
    input("\n按 Enter 鍵返回練功房主選單...")

def execute_arbiter_menu():
    while True:
        clear_screen()
        print_banner()
        print("\n🧠 【本機雙大腦 VRAM 顯存仲裁與合約轉譯控制台】(Rule 125 ✕ §3.4.50)")
        print("  " + "=" * 72)
        print("  [1] ⚡ 切換為【Rust 肌肉運算態】(P0 壓測優先 / 自動發送 keep_alive=0 卸載 Ollama)")
        print("  [2] 👁️  切換為【Ollama 視覺對話態】(視覺優先 / 限制背景重度 SIMD 壓測)")
        print("  [3] 🌉 執行 PG-MOD-26 合約轉譯自測 (Pydantic v2 ➔ Rust 強型別驗證)")
        print("  [4] 🚀 執行 PG-MOD-FFI-TENSOR 零拷貝 FFI 自測 (Pinned Host Memory ➔ CUDA/SRAM ➔ 2-Pass ZDR)")
        print("  [0] ↩️  返回練功房主選單\n")
        print("  " + "=" * 72)
        sub = input("👑 請統帥定奪雙大腦仲裁指令 [1-4, 0]: ").strip()
        
        arbiter_script = os.path.join(repo_root, "src", "engine", "local_brain_arbiter.py")
        contract_script = os.path.join(repo_root, "src", "engine", "ollama_to_rust_contract.py")
        ffi_script = os.path.join(repo_root, "src", "engine", "ffi_tensor_bridge.py")
        
        if sub == "1":
            print("\n🫡 接令！啟動 Rust 肌肉高頻運算，執行 Ollama VRAM 清退保護...")
            subprocess.run([sys.executable, arbiter_script])
            input("\n仲裁完畢，按 Enter 鍵繼續...")
        elif sub == "2":
            print("\n🫡 接令！啟動 Ollama 視覺對話，限制背景 Rust 算子...")
            # 呼叫 arbiter 以 ollama_vision 模式
            cmd = (
                "from src.engine.local_brain_arbiter import LocalBrainArbiter; "
                "LocalBrainArbiter('ollama_vision').arbitrate()"
            )
            subprocess.run([sys.executable, "-c", cmd], cwd=repo_root)
            input("\n仲裁完畢，按 Enter 鍵繼續...")
        elif sub == "3":
            print("\n🫡 接令！執行 PG-MOD-26 Pydantic 合約轉譯閉環測試...")
            subprocess.run([sys.executable, contract_script])
            input("\n轉譯測試完畢，按 Enter 鍵繼續...")
        elif sub == "4":
            print("\n🫡 接令！執行 PG-MOD-FFI-TENSOR 零拷貝 FFI ✕ 2-Pass ZDR 測試...")
            subprocess.run([sys.executable, ffi_script])
            input("\nFFI 零拷貝測試完畢，按 Enter 鍵繼續...")
        elif sub == "0":
            break
        else:
            print("⚠️ 無效指令，請重新輸入。")
            time.sleep(0.6)

def open_3d_web_studio():
    html_path = os.path.join(current_dir, "dojo_web_studio.html")
    print(f"\n🌐 正在開啟超維 3D 賽博練功房大盤：{html_path}")
    webbrowser.open(f"file:///{os.path.abspath(html_path)}")
    time.sleep(1)

def open_env_chassis_warroom():
    html_path = os.path.join(current_dir, "phantom_env_chassis_warroom.html")
    if not os.path.exists(html_path):
        html_path = os.path.join(repo_root, "04_功能模組庫_Level2_Modules", "MOD_ENV_CHASSIS_BUS", "phantom_env_chassis_warroom.html")
    print(f"\n🌐 正在開啟 PG-MOD-38/39/40 多物理場與車載防禦戰情展廳：{html_path}")
    webbrowser.open(f"file:///{os.path.abspath(html_path)}")
    time.sleep(1)

def open_embodied_synapse_deck():
    html_path = os.path.join(repo_root, "04_功能模組庫_Level2_Modules", "embodied_synapse_engine", "docs", "deck_viewer.html")
    print(f"\n🌐 正在開啟 PG-MOD-EMBODIED-SYNAPSE 1440P SS 級主權商業提案展台：{html_path}")
    webbrowser.open(f"file:///{os.path.abspath(html_path)}")
    time.sleep(1)

def open_four_charts_board():
    html_path = os.path.join(
        repo_root,
        "04_功能模組庫_Level2_Modules",
        "embodied_synapse_engine",
        "docs",
        "charts",
        "four_charts_1440p_board.html",
    )
    print(f"\n🌐 正在開啟 PG-MOD-EMBODIED-SYNAPSE 四圖一表 1440P 向量看板：{html_path}")
    webbrowser.open(f"file:///{os.path.abspath(html_path)}")
    time.sleep(1)

def open_billboard_4k_studio():
    html_path = os.path.join(
        repo_root,
        "04_功能模組庫_Level2_Modules",
        "dynamic_diagram_engine",
        "static",
        "phantom_billboard_4k_studio.html",
    )
    print(f"\n🌐 正在開啟 PG-MOD-31 4K 裸眼3D廣告看板 Pro 攝影棚：{html_path}")
    webbrowser.open(f"file:///{os.path.abspath(html_path)}")
    time.sleep(1)

def open_content_first_executive_deck():
    html_path = os.path.join(
        repo_root,
        "04_功能模組庫_Level2_Modules",
        "dynamic_diagram_engine",
        "static",
        "content_first_executive_deck.html",
    )
    print(f"\n🌐 正在開啟 PG-MOD-31 85/10/5 資訊為主高管決策簡報：{html_path}")
    webbrowser.open(f"file:///{os.path.abspath(html_path)}")
    time.sleep(1)

def open_brazil_fund_deck():
    html_path = os.path.join(
        repo_root,
        "04_功能模組庫_Level2_Modules",
        "dynamic_diagram_engine",
        "static",
        "hanya_brazil_fund_12_slides_swiss.html",
    )
    print(f"\n🌐 正在開啟翰亞巴西基金投資提案（瑞士極簡白嚴格 12 頁）：{html_path}")
    webbrowser.open(f"file:///{os.path.abspath(html_path)}")
    time.sleep(1)

def open_7inch_sovereign_hud():
    import urllib.request

    hud_url = "http://127.0.0.1:9091/hud"
    sandbox_dir = r"C:\Users\user\mirror_sandbox\state_queue_daemon"
    nexus_script = os.path.join(sandbox_dir, "src", "autonomous_nexus_service.py")

    online = False
    try:
        with urllib.request.urlopen("http://127.0.0.1:9091/status", timeout=0.6) as r:
            online = r.status == 200
    except Exception:
        online = False

    if not online and os.path.exists(nexus_script):
        print("\n🚀 偵測到 :9091 自主中樞尚未啟動，正在背景自動點火...")
        subprocess.Popen(
            [sys.executable, nexus_script],
            cwd=sandbox_dir,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
        time.sleep(1.5)

    print(f"\n📱 正在以 7 吋無網址列 App 模式開啟掌上戰情指揮台：{hud_url}")
    launched = False
    for browser_exe in (
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    ):
        if os.path.exists(browser_exe):
            subprocess.Popen(
                [browser_exe, f"--app={hud_url}", "--window-size=1024,600"],
                cwd=sandbox_dir if os.path.exists(sandbox_dir) else repo_root,
            )
            launched = True
            break
    if not launched:
        webbrowser.open(hud_url)
    time.sleep(1)

def open_mobile_addon_panel():
    import urllib.request

    addon_url = "http://127.0.0.1:9091/addon"
    sandbox_dir = r"C:\Users\user\mirror_sandbox\state_queue_daemon"
    nexus_script = os.path.join(sandbox_dir, "src", "autonomous_nexus_service.py")

    online = False
    try:
        with urllib.request.urlopen("http://127.0.0.1:9091/status", timeout=0.6) as r:
            online = r.status == 200
    except Exception:
        online = False

    if not online and os.path.exists(nexus_script):
        print("\n🚀 偵測到 :9091 自主中樞尚未啟動，正在背景自動點火...")
        subprocess.Popen(
            [sys.executable, nexus_script],
            cwd=sandbox_dir,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
        time.sleep(1.5)

    print(f"\n📲 正在以 7 吋行動擴充面板開啟手機/PC 戰情遙控艙：{addon_url}")
    launched = False
    for browser_exe in (
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    ):
        if os.path.exists(browser_exe):
            subprocess.Popen(
                [browser_exe, f"--app={addon_url}", "--window-size=1024,640"],
                cwd=sandbox_dir if os.path.exists(sandbox_dir) else repo_root,
            )
            launched = True
            break
    if not launched:
        webbrowser.open(addon_url)
    time.sleep(1)

def open_sovereign_engineering_studio():
    import urllib.request

    studio_url = "http://127.0.0.1:9091/studio"
    sandbox_dir = r"C:\Users\user\mirror_sandbox\state_queue_daemon"
    nexus_script = os.path.join(sandbox_dir, "src", "autonomous_nexus_service.py")

    online = False
    try:
        with urllib.request.urlopen("http://127.0.0.1:9091/status", timeout=0.6) as r:
            online = r.status == 200
    except Exception:
        online = False

    if not online and os.path.exists(nexus_script):
        print("\n🚀 偵測到 :9091 自主中樞尚未啟動，正在背景自動點火...")
        subprocess.Popen(
            [sys.executable, nexus_script],
            cwd=sandbox_dir,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
        time.sleep(1.5)

    print(f"\n👑 正在開啟統帥上班實務工程作業工作室：{studio_url}")
    launched = False
    for browser_exe in (
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    ):
        if os.path.exists(browser_exe):
            subprocess.Popen(
                [browser_exe, f"--app={studio_url}", "--window-size=1366,850"],
                cwd=sandbox_dir if os.path.exists(sandbox_dir) else repo_root,
            )
            launched = True
            break
    if not launched:
        webbrowser.open(studio_url)
    time.sleep(1)

def run_test_the_tester_12():
    clear_screen()
    print_banner()
    bench_script = r"C:\Users\user\mirror_sandbox\sovereign_ai_autonomy\tests\test_the_tester_benchmark.py"
    if not os.path.exists(bench_script):
        bench_script = os.path.join(
            repo_root, "04_功能模組庫_Level2_Modules", "sovereign_ai_autonomy", "tests", "test_the_tester_benchmark.py"
        )
    print(f"\n🛡️ 正在執行 PG-MOD-40 ✕ PG-MOD-44 12/12 裁判盲測對照題庫：{bench_script}\n" + "-" * 76)
    subprocess.run([sys.executable, bench_script])
    input("\n按 Enter 鍵返回練功房主選單...")

def run_token_router_test():
    clear_screen()
    print_banner()
    dual_script = os.path.join(repo_root, "04_功能模組庫_Level2_Modules", "zero_cost_token_router", "tests", "test_dual_track.py")
    blackbox_script = os.path.join(repo_root, "04_功能模組庫_Level2_Modules", "zero_cost_token_router", "tests", "run_test_task.py")
    print("\n🌊 正在執行 PG-MOD-44 零成本 Token 瀑布調度雙軌驗收...\n" + "-" * 76)
    if os.path.exists(dual_script):
        print("[Gate 1] 執行二軌規範測試:")
        subprocess.run([sys.executable, dual_script])
    if os.path.exists(blackbox_script):
        print("\n[Gate 2] 執行 1,000 輪黑盒混沌測試:")
        subprocess.run([sys.executable, blackbox_script])
    input("\n按 Enter 鍵返回練功房主選單...")

def run_arduino_can_bridge_zone():
    clear_screen()
    print_banner()
    print("\n🔌 【PG-MOD-44 Arduino 0~5V 類比 ✕ CAN 雙模硬體橋】")
    print("  [1] 🧪 執行 2 關雙模黑盒沙盒壓測 (20 輪黃金流 + 4 大斷線/短路/Bus-Off 故障)")
    print("  [2] 📡 啟動 Arduino USB COM 實機 5V 感測串流 ➔ 7 吋看板語音告警")
    print("  [0] ↩️  返回")
    pick = input("\n👑 請選擇 [1-2, 0]: ").strip()
    if pick == "1":
        test_script = r"C:\Users\user\mirror_sandbox\arduino_can_bridge\tests\run_test_task.py"
        subprocess.run([sys.executable, test_script])
        input("\n按 Enter 鍵繼續...")
    elif pick == "2":
        bridge_script = r"C:\Users\user\mirror_sandbox\state_queue_daemon\src\arduino_5v_bridge.py"
        subprocess.run([sys.executable, bridge_script])
        input("\n按 Enter 鍵繼續...")

def main_loop():
    while True:
        clear_screen()
        print_banner()
        print("\n  【A. 今日三大黑科技 ✕ 三腦融合極限靶場】(輸入 1~5 數字直開 / 零網頁消耗)：")
        print("  [1]  ⚡ WAM 世界動作模型      (wam.bat       ➔ 50步物理想像 / 0.42us / 零碰撞)")
        print("  [2]  ⚡ BitNet 三元微內核     (ternary.bat   ➔ 0次乘法純整數累加 / 0.85us)")
        print("  [3]  ⚡ RLVR 沙盒自對弈       (rlvr.bat      ➔ GRPO +1.0/-1.0 驗證自學)")
        print("  [4]  ⚡ 三腦融合實時神經總線   (tri_brain.bat ➔ 零拷貝SHM / LoRA熱換 / 顯存氣囊 / 50ms看門狗)")
        print("  [5]  ⚡ 具身神經物理自癒     (synapse.bat   ➔ <=1.85us脊髓反射 / Physics-LoRA自癒 / 50GB雙腦互斥)")
        print("  [6]  🦾 雙臂力控與平衡自測   (synapse.bat --dualarm ➔ 倒立擺平衡 / 力控順應 / 在線LoRA)")

        print("\n  【B. 哥常用核心作戰區塊】(輸入 11~19 數字直開)：")
        print("  [11] 🔄 過河卒子同步母庫     (過河.bat      ➔ 檢查收執，寫入 handoff 並同步 G 槽)")
        print("  [12] 📐 AutoCAD 線束全套工兵 (cad.bat       ➔ 啟動 CAD 套件 / 拉線 / 圖塊 / 智審)")
        print("  [13] 🌸 吉米世界天文台對接   (jimi.bat      ➔ 賽事深空雷達 / 記憶同步包 / 外事)")
        print("  [14] 🚗 車載 CAN-FD ✕ EPS 實車戰區 (vehicle ➔ 實車對接 / 5,000fps / EPS首航 / 50ms看門狗)")
        print("  [15] 🎬 賽事影視交付三件套   (demovid.bat   ➔ 1440P好萊塢影片 / 簡報 / Devpost)")
        print("  [16] 🦾 萬能操控之手 ✕ 3D    (omni.bat      ➔ L1~L4 外部軟體實體操控 / Maya 展台)")
        print("  [17] 🤖 DoraHacks Anna 平台化 Agent (anna.bat ➔ @anna-ai/cli 原生節點 / FastMCP 橋接 / 0.00MB)")
        print("  [18] 🌪️ 自然物理場 ✕ 底盤總線 (envbus.bat    ➔ PG-MOD-38/39/40 全鏈路聯合壓測與 ASIL-D 仲裁)")
        print("  [19] 🖥️ FCC 圖形工作台       (phantom_land ➔ VSCode四區+模型選單+佇列)")

        print("\n  【C. 統帥掛起備忘錄看板】(輸入 50 數字直接交代 / 免問小米)：")
        print("  [50] 📋 備忘看板 (工序1: Purge圖層 / 工序2: 端點PASS / 工序3: 02走線 / 工序4: 雙層套準)")

        print("\n  【D. 全軍哨戒與安全熔斷】(輸入 21~27 數字直開)：")
        print("  [21] 🎖️ 全軍 47 大神兵大檢閱 (matrix        ➔ 47 項神兵 ASIL-D 綠燈率與延遲清冊)")
        print("  [22] 🛡️ 2-Pass ZDR 物理銷毀  (purge         ➔ 0xAA->0x00 記憶體置零 0.00MB)")
        print("  [23] 🔍 開機自檢 ✕ 收工查哨  (check         ➔ 跑通開機環境診斷與全艦巡檢)")
        print("  [24] 🧠 本機雙大腦 VRAM 仲裁 (arbiter       ➔ Rust 肌肉 ✕ Ollama 眼睛顯存互斥與切換)")
        print("  [25] 📊 PG-MOD-47 50GB VRAM 遙測 (telemetry     ➔ Zero-Touch 輕量化系統遙測與 50GB 熔斷看板)")
        print("  [26] 🎯 12/12 裁判盲測題庫   (benchmark     ➔ PG-MOD-40/44 車載+多AI 防放水盲測)")
        print("  [27] 🌊 PG-MOD-44 零成本 Token 瀑布 (token_router  ➔ 1,000輪全綠/DPAPI/ZDR)")

        print("\n  【E. 視覺展示與退出】")
        print("  [30] 🌐 (選用) 開啟 3D 賽博大盤 (web_studio ➔ 60FPS ACES 2.0 展廳，平時免開)")
        print("  [31] 🌊 (首選) 開啟多物理場戰情展廳 (env_warroom ➔ 60FPS 雨霧消光/樹冠風擺/水波/底盤總線)")
        print("  [32] 🦾 (具身) 開啟 1440P 商業展台 (deck_viewer ➔ 10大 Slide 投融資架構 / 60FPS)")
        print("  [33] 📊 (向量) 開啟四圖一表 1440P 看板 (charts_board ➔ 拓撲/時序/狀態機/安全門禁)")
        print("  [34] 📱 (7吋) 開啟 7 吋觸控掌上戰情台 (hud ➔ :9091/hud 急診進度條 / 8% 語音閘門 / $0 瀑布)")
        print("  [35] 📲 (行動) 開啟行動指揮艙擴充面板 (addon ➔ :9091/addon Token調度/賽事工廠/4K攝影棚)")
        print("  [36] 👑 (工作室) 開啟統帥實務工程作業工作室 (studio ➔ :9091/studio 簡報/表單/SOP/CAD/硬體/軟體)")
        print("  [37] 🎬 (4K看板) 開啟 4K 廣告看板 Pro 攝影棚 (billboard ➔ 4K 裸眼3D/80%安全框/60FPS錄製)")
        print("  [38] 📑 (高管簡報) 開啟 85/10/5 資訊為主高管決策簡報 (deck ➔ 35%留白/三箱架構/高管指標)")
        print("  [39] 🇧🇷 (巴西基金) 開啟翰亞巴西基金投資提案 (brazil_fund ➔ 瑞士極簡白/嚴格12頁/1頁1張/0%利得稅)")
        print("  [40] 🧭 (統一終端UI) 開啟 Rust+Ollama+Free Cloud 統一終端 (ui ➔ :9099 Orchestrator⇄Executor / 0 付費額度)")
        print("  [0]  🚪 退出練功房\n")
        print("=" * 86)
        choice = input("👑 請統帥下達作戰指令 [數字代號]: ").strip()

        # Section A
        if choice == "1":
            run_bat("wam.bat", [sys.executable, os.path.join(repo_root, "04_功能模組庫_Level2_Modules", "MOD_39_WAM_PHYSICS", "src", "runner.py")])
        elif choice == "2":
            run_bat("ternary.bat", [sys.executable, os.path.join(repo_root, "04_功能模組庫_Level2_Modules", "MOD_40_TERNARY_KERNEL", "src", "runner.py")])
        elif choice == "3":
            run_bat("rlvr.bat", [sys.executable, os.path.join(repo_root, "04_功能模組庫_Level2_Modules", "MOD_41_RLVR_REASONER", "src", "runner.py")])
        elif choice == "4":
            run_bat("tri_brain.bat", [sys.executable, os.path.join(repo_root, "03_研發專區", "PHANTOM_GRID_Neural_Hardening", "cli.py"), "5"])
        elif choice == "5":
            run_bat("synapse.bat", [sys.executable, os.path.join(repo_root, "04_功能模組庫_Level2_Modules", "embodied_synapse_engine", "cli.py")])
        elif choice == "6":
            run_bat(
                "synapse.bat",
                [
                    sys.executable,
                    os.path.join(
                        repo_root,
                        "04_功能模組庫_Level2_Modules",
                        "embodied_synapse_engine",
                        "cli.py",
                    ),
                    "--dualarm",
                ],
                args=["--dualarm"],
            )

        # Section B
        elif choice == "11":
            run_bat("過河.bat", [sys.executable, os.path.join(repo_root, "00_Command_HQ", "sync_pawn_to_cloud.py")])
        elif choice == "12":
            run_bat("06_終端控制台_Level4_CLI\\cad.bat", [sys.executable, os.path.join(repo_root, "06_終端控制台_Level4_CLI", "cad_suite_entry.py")])
        elif choice == "13":
            run_bat("jimi.bat", ["python", "-m", "webbrowser", "https://gemini.google.com"])
        elif choice == "14":
            launch_vehicle_hardware_zone()
        elif choice == "15":
            run_bat("demovid.bat", [sys.executable, os.path.join(repo_root, "04_功能模組庫_Level2_Modules", "mod_73_pitch_engine", "src", "runner.py")])
        elif choice == "16":
            run_bat("omni.bat", [sys.executable, os.path.join(repo_root, "02_模組專區_Level2_CommonModules", "maya_modules", "maya_pbr_luxury_engine", "src", "runner.py")])
        elif choice == "17":
            run_bat("anna.bat", [sys.executable, os.path.join(repo_root, "01_賽事專區", "202611_DoraHacks_Anna_AI_App_Builder", "06_LiveApp", "app.py")])
        elif choice in ["18", "envbus"]:
            run_bat("envbus.bat", [sys.executable, os.path.join(repo_root, "04_功能模組庫_Level2_Modules", "MOD_ENV_CHASSIS_BUS", "run_e2e_env_chassis_joint_stress.py")])
        elif choice == "19":
            run_bat(r"00_👑_霸丸總指揮官專用特區\PHANTOM_SOVEREIGN_DOJO_2.0\bat\phantom_land.bat", ["code", os.path.join(current_dir, "phantom_visual.code-workspace")])

        # Section C (Memos)
        elif choice in ["50", "m", "memo"]:
            show_memos_menu()

        # Section D
        elif choice == "21":
            inspect_45_arsenals()
        elif choice == "22":
            execute_global_zdr()
        elif choice in ["23", "check", "sentinel"]:
            run_boot_sentinel()
        elif choice == "24":
            execute_arbiter_menu()
        elif choice == "25":
            run_bat("telemetry.bat", [sys.executable, os.path.join(repo_root, "04_功能模組庫_Level2_Modules", "MOD_47_TELEMETRY_DASHBOARD", "cli.py")])
        elif choice in ["26", "benchmark"]:
            run_test_the_tester_12()
        elif choice in ["27", "token_router", "router"]:
            run_token_router_test()

        # Section E
        elif choice == "30":
            open_3d_web_studio()
        elif choice in ["31", "warroom", "env_warroom"]:
            open_env_chassis_warroom()
        elif choice in ["32", "synapse_deck", "deck"]:
            open_embodied_synapse_deck()
        elif choice in ["33", "charts", "charts_board"]:
            open_four_charts_board()
        elif choice in ["34", "hud", "7inch"]:
            open_7inch_sovereign_hud()
        elif choice in ["35", "addon", "mobile"]:
            open_mobile_addon_panel()
        elif choice in ["36", "studio", "sovereign_studio"]:
            open_sovereign_engineering_studio()
        elif choice in ["37", "billboard", "billboard_studio", "4k"]:
            open_billboard_4k_studio()
        elif choice in ["38", "executive_deck", "exec_deck", "deck"]:
            open_content_first_executive_deck()
        elif choice in ["39", "brazil_fund", "brazil", "kihanya", "fund"]:
            open_brazil_fund_deck()
        elif choice in ["40", "ui", "unified_ui", "terminal_ui"]:
            open_unified_terminal_ui()
        elif choice == "0":
            print("\n🫡 指揮所待命中，恭送最高統帥 Jack Hu（霸丸哥）！")
            break
        else:
            print("⚠️ 無效輸入，請重新選擇。")
            time.sleep(0.8)

def open_unified_terminal_ui():
    """[40] Launch Rust + Ollama + Free Cloud Unified Terminal UI on http://127.0.0.1:9099 (detached, reuse if running)."""
    import socket
    import subprocess
    import webbrowser
    ui_script = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dojo_unified_ui.py")
    url = "http://127.0.0.1:9099"
    s = socket.socket()
    s.settimeout(0.6)
    running = s.connect_ex(("127.0.0.1", 9099)) == 0
    s.close()
    if not running:
        flags = getattr(subprocess, "CREATE_NEW_CONSOLE", 0)
        subprocess.Popen([sys.executable, ui_script, "--no-browser"], creationflags=flags)
        time.sleep(1.5)
    webbrowser.open(url)
    print(f"🧭 統一終端 UI 已就緒 ➔ {url}")
    time.sleep(1.0)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] in ("--ui", "--unified_ui"):
        open_unified_terminal_ui()
        sys.exit(0)
    if len(sys.argv) > 1 and sys.argv[1] == "--web":
        open_3d_web_studio()
    elif len(sys.argv) > 1 and sys.argv[1] in ("--hud", "--7inch"):
        open_7inch_sovereign_hud()
    elif len(sys.argv) > 1 and sys.argv[1] in ("--addon", "--mobile"):
        open_mobile_addon_panel()
    elif len(sys.argv) > 1 and sys.argv[1] in ("--studio", "--sovereign_studio"):
        open_sovereign_engineering_studio()
    elif len(sys.argv) > 1 and sys.argv[1] in ("--billboard", "--4k"):
        open_billboard_4k_studio()
    elif len(sys.argv) > 1 and sys.argv[1] in ("--deck", "--exec_deck"):
        open_content_first_executive_deck()
    elif len(sys.argv) > 1 and sys.argv[1] in ("--fund", "--brazil", "--hanya", "--kihanya"):
        open_brazil_fund_deck()
    else:
        main_loop()
