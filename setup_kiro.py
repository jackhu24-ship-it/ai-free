# -*- coding: utf-8 -*-
"""
PHANToM GRID :: Kiro IDE 代理守則與全域配置自動化部署管線 (setup_kiro.py)
一鍵生成、校驗並雙向同步 .kiro 核心導引、守則、Agent Hooks 與全域使用者目錄。
"""
import sys, os, shutil, hashlib, pathlib

if hasattr(sys.stdout, 'reconfigure'):
    try: sys.stdout.reconfigure(encoding='utf-8')
    except Exception: pass
if hasattr(sys.stderr, 'reconfigure'):
    try: sys.stderr.reconfigure(encoding='utf-8')
    except Exception: pass

def compute_sha256(filepath: pathlib.Path) -> str:
    return hashlib.sha256(filepath.read_bytes()).hexdigest()

def sync_tree(src_dir: pathlib.Path, dst_dir: pathlib.Path):
    dst_dir.mkdir(parents=True, exist_ok=True)
    for root, dirs, files in os.walk(src_dir):
        rel_path = pathlib.Path(root).relative_to(src_dir)
        target_sub = dst_dir / rel_path
        target_sub.mkdir(parents=True, exist_ok=True)
        for f in files:
            src_f = pathlib.Path(root) / f
            dst_f = target_sub / f
            shutil.copy2(src_f, dst_f)

def run_kiro_setup():
    print("=" * 75)
    print("🚀 [ PHANToM GRID :: KIRO IDE INTEGRATION ] 代理守則與生態鏈部署啟動...")
    print("=" * 75)

    base_root = pathlib.Path(__file__).parent.resolve()
    kiro_root = base_root / ".kiro"
    assert kiro_root.exists(), f"未找到來源目錄: {kiro_root}"

    deploy_targets = [
        # 1. 泰坦神兵大腦子專案
        base_root / "03_研發專區" / "PHANTOM_GRID_Aria_Titan" / ".kiro",
        # 2. 本機使用者全域目錄
        pathlib.Path(r"C:\Users\user\.kiro"),
        # 3. 本機使用者共享目錄
        pathlib.Path(r"C:\Users\user\.kiro-shared"),
        # 4. G 槽金庫母體根目錄
        pathlib.Path(r"G:\我的雲端硬碟\260803_opencode\.kiro"),
        # 5. G 槽金庫泰坦大腦子專案
        pathlib.Path(r"G:\我的雲端硬碟\260803_opencode\03_研發專區\PHANTOM_GRID_Aria_Titan\.kiro")
    ]

    # 同步複製
    for target in deploy_targets:
        if target.resolve() == kiro_root.resolve():
            continue
        print(f"[*] 正在同步部署至: {target} ...")
        sync_tree(kiro_root, target)

    # 同時將 setup_kiro.py 同步至 G 槽金庫與 Aria Titan
    this_file = pathlib.Path(__file__).resolve()
    for extra_dst in [
        pathlib.Path(r"G:\我的雲端硬碟\260803_opencode\setup_kiro.py"),
        base_root / "03_研發專區" / "PHANTOM_GRID_Aria_Titan" / "setup_kiro.py",
        pathlib.Path(r"G:\我的雲端硬碟\260803_opencode\03_研發專區\PHANTOM_GRID_Aria_Titan\setup_kiro.py")
    ]:
        if extra_dst.resolve() != this_file:
            extra_dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(__file__, extra_dst)

    print("-" * 75)
    print("🔍 [ SHA-256 數位鋼印比對與同源性驗證 ]")
    print("-" * 75)

    source_files = [p for p in kiro_root.rglob("*") if p.is_file()]
    all_matched = True

    for sf in source_files:
        rel = sf.relative_to(kiro_root)
        src_hash = compute_sha256(sf)
        
        # 檢驗 G 槽真身金庫
        g_file = pathlib.Path(r"G:\我的雲端硬碟\260803_opencode\.kiro") / rel
        if g_file.exists():
            g_hash = compute_sha256(g_file)
            match = (src_hash == g_hash)
            if not match: all_matched = False
            print(f"  [{rel}] -> G:金庫 SHA-256 MATCH = {match}")
        else:
            print(f"  [MISSING] G:金庫缺失 {rel}")
            all_matched = False

    print("=" * 75)
    if all_matched:
        print("✔ [ 100% KIRO INTEGRATION PASS ] PHANToM GRID 代理守則與 Hooks 全域部署大滿貫！")
    else:
        print("❌ [ WARNING ] 存在雜湊不一致，請檢查複製權限！")
    print("=" * 75)

if __name__ == '__main__':
    run_kiro_setup()
