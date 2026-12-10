# -*- coding: utf-8 -*-
"""
PHANToM GRID :: Ratify Full Audit Pitfall Decrees (§3.4.43)
Permanently seals syntax anti-tear, absolute pathing, and cache isolation into AGENTS.md & handoff.md.
SSOT Root: G:\\我的雲端硬碟\\260803_opencode\\
"""
from pathlib import Path
import datetime

MOTHER_ROOT = Path(r"G:\我的雲端硬碟\260803_opencode")

timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

DECREE_TEXT = f"""

---

## 🏛️ PHANToM GRID :: 秘書處立案法典增量 (§3.4.43 全域盤查天條)
> **立案時間** : {timestamp} CST
> **最高統帥** : 🎖️ 霸丸總指揮官 Jack Hu (Solo Architect)
> **執行秘書** : 👩‍💼 小米 (Command Post / Central Customs Authority)
> **唯一最高判定標準** : 全部依照檔案結構和官方或 PHANToM GRID 的要求為判定標準！

### 【§3.4.43 全域建置零撕裂、絕對路徑與快取物理隔離綜合天條】
1. **【防引號撕裂】** : 凡動態生成之代碼與白皮書，全面禁止 f-string 內嵌反斜線引號，字串拼接一律採用純英數標準格式化，終端輸出 100% 純 ASCII 英文，徹底根除 `unterminated string literal`。
2. **【防路徑漂移】** : 全域所有執行腳本內部全面強制使用 `Path(__file__).resolve().parent` 綁定絕對路徑，終端機調用指令全面標配雙引號絕對路徑，嚴禁受 CWD 目錄漂移干擾。
3. **【防快取污染】** : 嚴禁在生成腳本內直接動態 import 執行剛落盤的模組；驗收一律透過終端機獨立 Python 子進程執行，杜絕 `__pycache__` 幽靈報錯。
"""

# 寫入 AGENTS.md
agents_file = MOTHER_ROOT / "AGENTS.md"
if agents_file.exists():
    content = agents_file.read_text(encoding="utf-8")
    if "§3.4.43" not in content:
        agents_file.write_text(content + DECREE_TEXT, encoding="utf-8")
        print(f"[SUCCESS] Appended §3.4.43 into AGENTS.md: {agents_file}")
    else:
        print("[INFO] AGENTS.md already contains §3.4.43.")

# 寫入 handoff.md
handoff_file = MOTHER_ROOT / "handoff.md"
if handoff_file.exists():
    h_content = handoff_file.read_text(encoding="utf-8")
    if "§3.4.43" not in h_content:
        handoff_file.write_text(h_content + "\n" + DECREE_TEXT, encoding="utf-8")
        print(f"[SUCCESS] Appended §3.4.43 into handoff.md: {handoff_file}")
    else:
        print("[INFO] handoff.md already contains §3.4.43.")

print("\n[✔] ALL AUDITED PITFALL LAWS PERMANENTLY SEALED IN MOTHER REPO!")