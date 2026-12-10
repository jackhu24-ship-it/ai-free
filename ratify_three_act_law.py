# -*- coding: utf-8 -*-
"""
PHANToM GRID :: Ratify §3.4.40 Three-Act Sovereign Workflow
Writes permanent constitutional decree into AGENTS.md and handoff.md.
"""
from pathlib import Path
import datetime

MOTHER_ROOT = Path(r"G:\我的雲端硬碟\260803_opencode")

DECREE_TEXT = f"""

---

## 🏛️ PHANToM GRID :: 最高立憲法典增量 (§3.4.40)
> **立憲時間** : {datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")} CST
> **最高統帥** : 🎖️ 霸丸總指揮官 Jack Hu (Solo Architect)
> **執行秘書** : 👩‍💼 小米 (Command Post / Central Customs Authority)

### 【§3.4.40 模組與賽事標準三動建置工法與雙重判定天條 (Three-Act Sovereign Workflow)】
* **唯一最高判定標準** : 
  **「全部依照檔案結構和官方或 PHANToM GRID 的要求為判定標準！」**
* **全域標準三動建置工法** :
  1. **第一動【抽屜骨架拓撲定錨】** : 優先建立 7 大標準資料夾結構（`docs/`, `diagrams/`, `src/`, `src/kernels/`, `src/engine/`, `tests/`, `assets/`, `assets/audit_receipts/`），注入 `.gitkeep` 佔位保全，確保路徑絕對存在。
  2. **第二動【規格立憲四圖一表先行】** : 生成包含滿血中文備註結構樹的 `README.md`、滿血四圖一表之技術白皮書 `SPEC_XX` 與 `TABLE_01_DEFENSE_MATRIX.md`，圖資獨立落盤 `diagrams/01~05.mmd`。
  3. **第三動【元素實裝與閉環驗收】** : 注入 `src/` 雙軌代碼、`tests/test_closure.py` 四大門禁與 `tests/run_test_task.py` 黑盒任務，實體存檔並秒級驗收，簽發 WORM 審計收執，同步交接檔案 `handoff.md`。
"""

agents_file = MOTHER_ROOT / "AGENTS.md"
if agents_file.exists():
    with open(agents_file, "a", encoding="utf-8") as f:
        f.write(DECREE_TEXT)
    print(f"[SUCCESS] Ratified decree into AGENTS.md: {agents_file}")

handoff_file = MOTHER_ROOT / "handoff.md"
if handoff_file.exists():
    with open(handoff_file, "a", encoding="utf-8") as f:
        f.write(DECREE_TEXT)
    print(f"[SUCCESS] Ratified decree into handoff.md: {handoff_file}")

print("\n[✔] §3.4.40 CONSTITUTIONAL DECREE PERMANENTLY SEALED IN MOTHER REPO!")