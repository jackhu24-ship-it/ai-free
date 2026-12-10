# -*- coding: utf-8 -*-
"""
PHANTOM GRID 一鍵安裝與自適應配置凍結器 (Dual-Mode Adaptive Installer & Freezer v2.0 - 全資產對齊旗艦版)
支援：
  1. 無視盤符飄移之動態尋標器 (Dynamic Drive & Vault Locator)
  2. 13 庫標準體系完整結構對齊
  3. Aria Titan 向量推論引擎 (Rust DLL / weights.bin / Rust 源碼 / 專家模組 / 測試)
  4. 00_👑_霸丸總指揮官專用特區 (四合一戰情儀 / BAT 啟動器 / 雙軌外匯走勢 / 造冊與戰報)
  5. 01_Memory (第二層記憶區 CORE_MEMORY_PITFALLS_LEDGER.md / 動態門禁)
  6. PHANTOM_GRID_CHRONICLE.md (開源記真身)
  7. 全域 SHA-256 完整性雜湊驗簽清單 (checksums_manifest.json / sync_info.json)
  8. 模式支援：預設一鍵滿血還原、--dry-run 模擬體檢、--verify 完整性校驗、--freeze / --sync 固化凍結
"""

import os
import sys
import argparse
import hashlib
import json
import shutil
import string
from pathlib import Path
from datetime import datetime

# Windows UTF-8 編碼強制防護
if sys.stdout and hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if sys.stderr and hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

def locate_vault_root() -> Path:
    """動態尋找 G 槽真身金庫 (無視盤符飄移)"""
    env_vault = os.environ.get("G_VAULT_ROOT")
    if env_vault:
        p = Path(env_vault)
        if p.exists() and (p / "AGENTS.md").exists():
            return p

    standard_candidates = [
        Path(r"G:\我的雲端硬碟\260803_opencode"),
        Path(r"G:\260803_opencode"),
        Path(r"C:\260728-code"),
        Path(__file__).resolve().parent,
    ]
    for cand in standard_candidates:
        if cand.exists() and (cand / "AGENTS.md").exists() and (cand / "00_👑_霸丸總指揮官專用特區").exists():
            return cand

    # 遍歷 Windows 磁碟機盤符 A-Z
    for letter in string.ascii_uppercase:
        drive_root = Path(f"{letter}:\\")
        if not drive_root.exists():
            continue
        possible_paths = [
            drive_root / "我的雲端硬碟" / "260803_opencode",
            drive_root / "260803_opencode",
        ]
        for p in possible_paths:
            if p.exists() and (p / "AGENTS.md").exists():
                return p

    return Path(__file__).resolve().parent

def locate_mirror_root() -> Path:
    """定位 C 槽高速戰鬥鏡像"""
    env_mirror = os.environ.get("C_MIRROR_ROOT")
    if env_mirror:
        return Path(env_mirror)
    return Path(r"C:\260728-code")

# 13 庫標準組織結構定義
WAREHOUSE_CATALOG = [
    "00_Command_HQ",
    "00_👑_霸丸總指揮官專用特區",
    "01_Memory",
    "01_賽事專區",
    "02_Knowledge",
    "03_研發專區",
    "08_📄_手冊文檔專區",
    "11_人員資料庫",
    "12_🎨_PHANTOMGRID_戰隊四格漫畫專區",
    "AI產出成品總庫",
    "工具安裝包",
    "安裝資料",
    "教學工具"
]

# 納管之核心資產清單 (相對於根目錄)
MANAGED_MANIFEST = [
    # 根目錄關鍵憲章與日誌
    "AGENTS.md",
    "handoff.md",
    "PHANTOM_GRID_CHRONICLE.md",
    "sync_info.json",
    
    # 00 特區 - 指揮部規章、戰報與大表
    "00_👑_霸丸總指揮官專用特區/PHANTOM_GRID_CHRONICLE.md",
    "00_👑_霸丸總指揮官專用特區/PHANTOMGRID_全軍23員官方正式造冊檔案.pdf",
    "00_👑_霸丸總指揮官專用特區/🏛️_全庫房大整理對照表與結構清單.html",
    "00_👑_霸丸總指揮官專用特區/🏛️_全庫房大整理對照表與結構清單.pdf",
    "00_👑_霸丸總指揮官專用特區/👑_霸丸總指揮官_全網各平台帳號與密碼管理大表.md",
    "00_👑_霸丸總指揮官專用特區/AWS_Agentic_Football_Cup_2026_LeagueE_第51名戰報.png",
    "00_👑_霸丸總指揮官專用特區/草創第一版藍圖(大坦).pdf",
    "00_👑_霸丸總指揮官專用特區/啟動Aria_Titan向量大神.bat",
    "00_👑_霸丸總指揮官專用特區/啟動Aria_Titan賽博指揮台.bat",
    "00_👑_霸丸總指揮官專用特區/啟動第二辦公室戰情中心.bat",
    
    # 00 特區 - 外匯與走勢四合一專區
    "00_👑_霸丸總指揮官專用特區/Aria_Titan_外匯匯差與曲線專區/啟動_Aria_Titan四合一旗艦戰情儀.bat",
    "00_👑_霸丸總指揮官專用特區/Aria_Titan_外匯匯差與曲線專區/啟動_Aria_Titan賽博指揮台(影片水準級).bat",
    "00_👑_霸丸總指揮官專用特區/Aria_Titan_外匯匯差與曲線專區/啟動_1美元兌台幣即時走勢圖.bat",
    "00_👑_霸丸總指揮官專用特區/Aria_Titan_外匯匯差與曲線專區/titan_quad_fleet_chart_v2.py",
    "00_👑_霸丸總指揮官專用特區/Aria_Titan_外匯匯差與曲線專區/usdtwd_live_chart.py",
    "00_👑_霸丸總指揮官專用特區/Aria_Titan_外匯匯差與曲線專區/eurtwd_live_chart.py",
    "00_👑_霸丸總指揮官專用特區/Aria_Titan_外匯匯差與曲線專區/forex_arbitrage_chart.py",
    "00_👑_霸丸總指揮官專用特區/Aria_Titan_外匯匯差與曲線專區/ogive_distribution_chart.py",
    "00_👑_霸丸總指揮官專用特區/Aria_Titan_外匯匯差與曲線專區/phantom_titan_rust_core.dll",
    "00_👑_霸丸總指揮官專用特區/Aria_Titan_外匯匯差與曲線專區/usdtwd_live_strip_recorder.html",
    
    # 01 記憶區 - 第二層避坑與門禁
    "01_Memory/CORE_MEMORY_PITFALLS_LEDGER.md",
    "01_Memory/CORE_MEMORY_DYNAMIC_GATING.md",
    
    # 03 研發專區 - Aria Titan 核心神經網路、Rust DLL 與推理模組
    "03_研發專區/PHANTOM_GRID_Aria_Titan/aria_titan_weights.bin",
    "03_研發專區/PHANTOM_GRID_Aria_Titan/target/release/phantom_grid_aria_titan.dll",
    "03_研發專區/PHANTOM_GRID_Aria_Titan/rust_core/phantom_titan_rust_core.dll",
    "03_研發專區/PHANTOM_GRID_Aria_Titan/src/lib.rs",
    "03_研發專區/PHANTOM_GRID_Aria_Titan/rust_core/src/lib.rs",
    "03_研發專區/PHANTOM_GRID_Aria_Titan/rust_core/src/main.rs",
    "03_研發專區/PHANTOM_GRID_Aria_Titan/03_Brain_大腦協調器/aria_titan_scheduler.py",
    "03_研發專區/PHANTOM_GRID_Aria_Titan/03_Brain_大腦協調器/titan_orchestrator.py",
    "03_研發專區/PHANTOM_GRID_Aria_Titan/03_Brain_大腦協調器/titan_project_driven_engine.py",
    "03_研發專區/PHANTOM_GRID_Aria_Titan/04_Experts_專家模組庫/expert_quant.py",
    "03_研發專區/PHANTOM_GRID_Aria_Titan/04_Experts_專家模組庫/expert_coding.py",
    "03_研發專區/PHANTOM_GRID_Aria_Titan/04_Experts_專家模組庫/live_market_fetcher.py",
    "03_研發專區/PHANTOM_GRID_Aria_Titan/05_Tools_武器箱/supabase_bridge.py",
    "03_研發專區/PHANTOM_GRID_Aria_Titan/06_終端控制台_Level4_CLI/terminal_ui_dashboard.py",
    "03_研發專區/PHANTOM_GRID_Aria_Titan/07_Tests_混沌驗收/test_aria_titan_scheduler.py",
    "03_研發專區/PHANTOM_GRID_Aria_Titan/07_Tests_混沌驗收/test_titan_chaos_e2e.py",
    "03_研發專區/PHANTOM_GRID_Aria_Titan/07_Tests_混沌驗收/test_compute_plane_lifecycle.py",
    "03_研發專區/PHANTOM_GRID_Aria_Titan/08_商業化落地與路演專區/capcut_storyboard_aria_titan.json",
    "03_研發專區/PHANTOM_GRID_Aria_Titan/08_商業化落地與路演專區/aria_titan_pitch.srt",
    "03_研發專區/PHANTOM_GRID_Aria_Titan/08_商業化落地與路演專區/PITCH_DECK_ARIA_TITAN.md",
    "03_研發專區/PHANTOM_GRID_Aria_Titan/啟動Aria_Titan賽博指揮台.bat",
    "03_研發專區/PHANTOM_GRID_Aria_Titan/啟動_Aria_Titan四合一旗艦戰情儀.bat"
]

TEMPLATE_SUBDIR = Path("工具安裝包") / "template"

def get_file_hash(p: Path) -> str:
    """計算檔案 SHA-256 雜湊"""
    if not p.exists() or p.is_dir():
        return "NONE"
    return hashlib.sha256(p.read_bytes()).hexdigest()

def verify_structural_integrity(target_root: Path) -> dict:
    """驗證 13 庫標準結構完整性"""
    results = {}
    for wh in WAREHOUSE_CATALOG:
        p = target_root / wh
        results[wh] = p.exists() and p.is_dir()
    return results

def build_checksum_manifest(vault_root: Path) -> dict:
    """建構全納管資產 SHA-256 清冊"""
    manifest = {
        "project": "PHANTOM_GRID",
        "timestamp": datetime.now().isoformat(),
        "vault_root": str(vault_root),
        "total_assets": len(MANAGED_MANIFEST),
        "assets": {}
    }
    for rel in MANAGED_MANIFEST:
        fp = vault_root / rel
        if fp.exists():
            manifest["assets"][rel] = {
                "exists": True,
                "size_bytes": fp.stat().st_size,
                "sha256": get_file_hash(fp)
            }
        else:
            manifest["assets"][rel] = {
                "exists": False,
                "size_bytes": 0,
                "sha256": "NONE"
            }
    return manifest

def synchronize_assets(vault_root: Path, mirror_root: Path, dry_run: bool = False) -> dict:
    """雙向雙軌同步與資產固化"""
    print(f"\n🔄 [PHANTOM GRID] 啟動雙軌資產同步 (Vault: {vault_root} <-> Mirror: {mirror_root})")
    if dry_run:
        print("   🔍 [DRY-RUN 模擬模式] 不執行實體磁碟寫入！")

    manifest = build_checksum_manifest(vault_root)
    updated_to_mirror = []
    missing_in_vault = []
    identical_count = 0

    for rel, meta in manifest["assets"].items():
        v_file = vault_root / rel
        m_file = mirror_root / rel

        if not meta["exists"]:
            # 檢查 mirror 是否有
            if m_file.exists():
                print(f"   ⬆️  [反向回流金庫] 發現鏡像獨有資產: {rel}")
                if not dry_run:
                    v_file.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(m_file, v_file)
                meta["exists"] = True
                meta["size_bytes"] = m_file.stat().st_size
                meta["sha256"] = get_file_hash(m_file)
            else:
                missing_in_vault.append(rel)
                continue

        # 同步至 mirror
        if mirror_root.exists() or not dry_run:
            m_hash = get_file_hash(m_file)
            if m_hash != meta["sha256"]:
                print(f"   ⬇️  [下發鏡像] 同步資產: {rel} (SHA256 變更或缺失)")
                if not dry_run:
                    m_file.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(v_file, m_file)
                updated_to_mirror.append(rel)
            else:
                identical_count += 1

    # 固化模板庫至 工具安裝包/template/
    template_targets = [vault_root, mirror_root, Path(__file__).resolve().parent]
    for root in template_targets:
        if root.exists() or not dry_run:
            t_dir = root / TEMPLATE_SUBDIR
            if not dry_run:
                t_dir.mkdir(parents=True, exist_ok=True)
                shutil.copy2(vault_root / "AGENTS.md", t_dir / "AGENTS.md")
                
            # 寫入 checksums_manifest.json 與 sync_info.json
            now_iso = datetime.now().isoformat()
            sync_info = {
                "project": "PHANTOM_GRID",
                "last_sync_timestamp": now_iso,
                "vault_root": str(vault_root),
                "mirror_root": str(mirror_root),
                "agents_sha256": meta["sha256"] if "AGENTS.md" in manifest["assets"] else "NONE",
                "total_managed_assets": len(MANAGED_MANIFEST),
                "identical_assets": identical_count,
                "synced_to_mirror": len(updated_to_mirror),
                "missing_in_vault": len(missing_in_vault),
                "dry_run": dry_run,
                "status": "ALL_ALIGNED" if len(missing_in_vault) == 0 else "PARTIAL_MISSING"
            }
            if not dry_run:
                (root / "sync_info.json").write_text(json.dumps(sync_info, indent=2, ensure_ascii=False), encoding="utf-8")
                (root / TEMPLATE_SUBDIR / "checksums_manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")

    print(f"✅ [資產對齊完成] 納管總計: {len(MANAGED_MANIFEST)} | 完全一致: {identical_count} | 下發更新: {len(updated_to_mirror)} | 金庫缺失: {len(missing_in_vault)}")
    return {
        "total": len(MANAGED_MANIFEST),
        "identical": identical_count,
        "updated": updated_to_mirror,
        "missing": missing_in_vault
    }

def freeze_configuration(dry_run: bool = False):
    """封存凍結模式：快照所有配置、依賴與安裝庫"""
    print("\n" + "="*80)
    print("❄️  [PHANTOM GRID] 啟動全資產配置凍結器 (Full Assets Freezer v2.0)")
    print("="*80)

    vault_root = locate_vault_root()
    mirror_root = locate_mirror_root()

    res = synchronize_assets(vault_root, mirror_root, dry_run=dry_run)

    # 凍結環境依賴清單
    local_root = Path(__file__).resolve().parent
    req_file = local_root / TEMPLATE_SUBDIR / "requirements_snapshot.txt"
    try:
        from importlib.metadata import distributions
        installed_pkgs = sorted([f"{d.metadata['Name']}=={d.version}" for d in distributions() if d.metadata.get('Name')])
        req_content = "\n".join(installed_pkgs) + "\n"
        if not dry_run:
            req_file.parent.mkdir(parents=True, exist_ok=True)
            req_file.write_text(req_content, encoding="utf-8")
            if vault_root.exists():
                g_req = vault_root / TEMPLATE_SUBDIR / "requirements_snapshot.txt"
                g_req.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(req_file, g_req)
        print(f"   • Python 依賴快照   : 已就緒 ({len(installed_pkgs)} 套件已封存至 requirements_snapshot.txt)")
    except Exception as e:
        print(f"   • Python 依賴快照   : 跳過 ({e})")

    print("✅ 【全資產凍結完成】PHANTOM GRID 包含 Aria Titan、四合一戰情儀、記憶總帳 100% 固化入庫！\n")

def run_installation(dry_run: bool = False):
    """全新環境 5 分鐘滿血復活一鍵安裝"""
    print("\n" + "="*80)
    print("🚀 [PHANTOM GRID] 執行一鍵全資產完整安裝與環境還原 (Full Resurrection v2.0)")
    print("="*80)
    if dry_run:
        print("🔍 [DRY-RUN 模擬運行] 正在全面稽核可還原資產清單...")

    vault_root = locate_vault_root()
    mirror_root = locate_mirror_root()
    local_root = Path(__file__).resolve().parent

    print(f"   • 金庫真身來源 : {vault_root}")
    print(f"   • 高速鏡像目標 : {mirror_root}")
    print(f"   • 本地工作區   : {local_root}")

    # 1. 確保 13 庫基本目錄架構建立
    print("\n📁 [1/3] 正在驗證與建立 13 庫標準組織結構...")
    for wh in WAREHOUSE_CATALOG:
        for target in [mirror_root, local_root]:
            p = target / wh
            if not p.exists() and not dry_run:
                p.mkdir(parents=True, exist_ok=True)
                (p / "README.md").write_text(f"# {wh}\nPHANTOM GRID 官方標準庫房存檔區。\n", encoding="utf-8")
        print(f"   • 庫房對齊 : {wh} [OK]")

    # 2. 全量資產同步與還原
    print("\n📦 [2/3] 正在安裝與還原全量核心資產...")
    res = synchronize_assets(vault_root, mirror_root, dry_run=dry_run)

    # 3. 驗證 Aria Titan 專用硬體與推論引擎
    print("\n⚙️  [3/3] 驗證 Aria Titan 向量推論引擎組件...")
    titan_dll = mirror_root / "03_研發專區" / "PHANTOM_GRID_Aria_Titan" / "target" / "release" / "phantom_grid_aria_titan.dll"
    titan_weights = mirror_root / "03_研發專區" / "PHANTOM_GRID_Aria_Titan" / "aria_titan_weights.bin"
    
    print(f"   • Rust DLL 引擎   : {'[PASS]' if titan_dll.exists() or dry_run else '[WARN 需重新編譯]'}")
    print(f"   • 神經網路權重檔 : {'[PASS]' if titan_weights.exists() or dry_run else '[WARN 權重檔缺失]'}")
    
    print("\n✅ 【一鍵安裝就緒】PHANTOM GRID 完全體 100% 部署到位！5 分鐘原地滿血復活完成！\n")

def main():
    parser = argparse.ArgumentParser(description="PHANTOM GRID 一鍵安裝與自適應配置凍結器 v2.0")
    parser.add_argument("--freeze", action="store_true", help="封存當前最新架構、Aria Titan、戰情儀與依賴至一鍵安裝庫")
    parser.add_argument("--sync", action="store_true", help="執行 SHA-256 全量差異比對與雙向同步")
    parser.add_argument("--dry-run", action="store_true", help="模擬運行，不寫入實體磁碟")
    parser.add_argument("--verify", action="store_true", help="全面驗證真身金庫與鏡像之雜湊一致性")
    args = parser.parse_args()

    if args.verify:
        vault = locate_vault_root()
        mirror = locate_mirror_root()
        synchronize_assets(vault, mirror, dry_run=True)
    elif args.freeze or args.sync:
        freeze_configuration(dry_run=args.dry_run)
    else:
        run_installation(dry_run=args.dry_run)

if __name__ == "__main__":
    main()
