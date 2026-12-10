# -*- coding: utf-8 -*-
"""
PHANToM GRID :: Kiro Agent Hook - on_spec_update
規格更新鉤子：當 SPEC_*.md 檔案被建立或修改時，自動驗證「四圖一表」規格完整性。
"""
import sys, os, re, pathlib

if hasattr(sys.stdout, 'reconfigure'):
    try: sys.stdout.reconfigure(encoding='utf-8')
    except Exception: pass

REQUIRED_PATTERNS = [
    ("圖一：系統總體拓撲圖", re.compile(r"圖一.*系統總體拓撲圖|System Topology", re.I)),
    ("圖一 Mermaid 拓撲 (graph TD)", re.compile(r"```mermaid\s+graph\s+TD", re.I)),
    ("圖二：全生命週期時序圖", re.compile(r"圖二.*全生命週期時序圖|Lifecycle Sequence", re.I)),
    ("圖二 Mermaid 時序 (sequenceDiagram)", re.compile(r"```mermaid\s+sequenceDiagram", re.I)),
    ("圖三：動態數值與阻尼狀態圖", re.compile(r"圖三.*動態數值與阻尼狀態圖|State Dynamics", re.I)),
    ("圖三 Mermaid 狀態 (stateDiagram)", re.compile(r"```mermaid\s+stateDiagram", re.I)),
    ("圖四：安全邊界與顯存熔斷圖", re.compile(r"圖四.*安全邊界與顯存熔斷圖|Security Boundary", re.I)),
    ("圖四 Mermaid 邊界 (graph LR)", re.compile(r"```mermaid\s+graph\s+LR", re.I)),
    ("表一：防禦矩陣表", re.compile(r"表一.*防禦矩陣表|臨界邊界與防禦矩陣表", re.I)),
]

def audit_spec_file(filepath: pathlib.Path) -> bool:
    print(f"[*] 執行 SPEC 白皮書規格審查: {filepath.name}")
    try:
        content = filepath.read_text(encoding='utf-8')
    except Exception as e:
        print(f"  ❌ 讀取失敗: {e}")
        return False

    missing = []
    for label, pattern in REQUIRED_PATTERNS:
        if not pattern.search(content):
            missing.append(label)

    if missing:
        print(f"  ❌ [FAIL] 缺少必備規格要素: {', '.join(missing)}")
        return False

    print(f"  ✔ [PASS] 四圖一表 100% 完整無損！符合 Spec-First 最高立憲規範。")
    return True

def main():
    target = sys.argv[1] if len(sys.argv) > 1 else None
    if target and os.path.exists(target):
        p = pathlib.Path(target)
        success = audit_spec_file(p)
        sys.exit(0 if success else 1)
    
    # 預設掃描當前工作區所有 SPEC 檔案
    print("=" * 70)
    print("🔍 [PHANToM GRID :: Kiro Hook] 全域 SPEC 白皮書四圖一表合規審計")
    print("=" * 70)
    specs = list(pathlib.Path(".").glob("**/SPEC_*.md"))
    if not specs:
        print("[*] 未發現 SPEC 檔案，跳過。")
        sys.exit(0)

    all_pass = True
    for s in specs:
        if not audit_spec_file(s):
            all_pass = False

    print("=" * 70)
    if all_pass:
        print(f"✔ [ALL SPEC PASS] 共 {len(specs)} 份白皮書全部合規！放行進入 Step 2 代碼實裝。")
        sys.exit(0)
    else:
        print("❌ [AUDIT REJECTED] 部分白皮書缺少必備圖表，請補齊後重試！")
        sys.exit(1)

if __name__ == '__main__':
    main()
