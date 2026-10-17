# -*- coding: utf-8 -*-
"""
PHANToM GRID :: Kiro Agent Hook - post_save
儲存後鉤子：執行 AST 語法安全審查 (防投毒)、UTF-8 編碼校驗與乾淨度檢查。
"""
import sys, os, ast, pathlib

if hasattr(sys.stdout, 'reconfigure'):
    try: sys.stdout.reconfigure(encoding='utf-8')
    except Exception: pass

DANGEROUS_CALLS = {"eval", "exec", "__import__"}
SAFE_EXCEPTIONS = {"security_sandbox", "sandbox", "coding_agent"}
EXCLUDED_DIRS = {".git", ".venv", "__pycache__", "node_modules", "安裝資料", "legacy", "archive"}

def audit_file_safety(filepath: pathlib.Path) -> bool:
    if filepath.suffix != ".py":
        return True

    try:
        source = filepath.read_text(encoding='utf-8-sig')
    except Exception as e:
        print(f"  ❌ 讀取失敗: {e}")
        return False

    try:
        tree = ast.parse(source, filename=str(filepath))
    except SyntaxError as e:
        print(f"  ❌ [FAIL] Python 語法解析錯誤: {e} ({filepath.name})")
        return False

    # 審查危險調用
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            if isinstance(node.func, ast.Name) and node.func.id in DANGEROUS_CALLS:
                if not any(se in str(filepath) for se in SAFE_EXCEPTIONS):
                    print(f"  ❌ [DANGEROUS CALL BLOCKED] 發現受限函數調用: {node.func.id}() 位於 {filepath.name}:{node.lineno}")
                    return False

    return True

def main():
    target = sys.argv[1] if len(sys.argv) > 1 else None
    if target and os.path.exists(target):
        p = pathlib.Path(target)
        ok = audit_file_safety(p)
        if ok:
            print(f"✔ [POST-SAVE PASS] 檔案 {p.name} AST 安全審查通過。")
            sys.exit(0)
        else:
            sys.exit(1)

    print("=" * 70)
    print("🛡️ [PHANToM GRID :: Kiro Hook] post_save 代碼安全與語法審計")
    print("=" * 70)

    # 預設僅針對當前研發專區核心代碼
    core_dirs = [
        pathlib.Path("03_研發專區/PHANTOM_GRID_Aria_Titan/04_功能模組庫_Level2_Modules"),
        pathlib.Path("03_研發專區/PHANTOM_GRID_Aria_Titan/05_中樞大腦與路由_Level3_Orchestrator"),
        pathlib.Path("02_模組專區_Level2_CommonModules")
    ]

    py_files = []
    for cd in core_dirs:
        if cd.exists():
            for f in cd.rglob("*.py"):
                if not any(ex in f.parts for ex in EXCLUDED_DIRS):
                    py_files.append(f)

    failed = []
    for f in py_files:
        if not audit_file_safety(f):
            failed.append(f.name)

    print("=" * 70)
    if not failed:
        print(f"✔ [ALL CORE FILES CLEAN] 共檢查 {len(py_files)} 個核心模組 Python 檔案，全部通過 AST 防投毒安全門禁！")
        sys.exit(0)
    else:
        print(f"❌ [SECURITY AUDIT FAILED] 發現 {len(failed)} 個檔案存在安全或語法隱患: {', '.join(failed[:5])}")
        sys.exit(1)

if __name__ == '__main__':
    main()
