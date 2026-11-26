# -*- coding: utf-8 -*-
"""
PHANToM GRID :: Three-Tier Memory Promotion Engine
Promotes L1 (handoff.md) -> L2 (GLOBAL_ELEMENTS_REGISTRY.md) & L3 (AGENTS.md)
SSOT Root: G:\\我的雲端硬碟\\260803_opencode\\
"""
from pathlib import Path
import datetime

MOTHER_ROOT = Path(r"G:\我的雲端硬碟\260803_opencode")

# 1. 提煉要升級至 L3 (最高憲法) 的踩坑法規全集
L3_CODEX_DECREES = """
---

## 🏛️ PHANToM GRID :: L3 立憲法典全集（§3.4.23 - §3.4.39 升級真身）
> **立憲時間** : {timestamp}
> **最高統帥** : 🎖️ 霸丸總指揮官 Jack Hu (Solo Architect)
> **執行秘書** : 👩‍💼 小米 (Command Post / Central Customs Authority)

### 【§3.4.23 Step 3 閉環測試腳本全面標配 Base64 原生落盤天條】
* **海關鐵律** : Step 3 單元測試腳本落盤一律採用純英數 Base64 單行轉譯解碼或實體檔案直寫，確保 0 語法錯誤。

### 【§3.4.24 核心自動化單元測試腳本全面採用純 ASCII 英文天條】
* **海關鐵律** : 快速落盤之測試腳本與 Runner，字串與 print 輸出強制 100% 純 ASCII 英文，徹底根除 Unicode 解碼錯誤。

### 【§3.4.25 終端剪貼簿字首丟失與超長指令絕對防線天條】
* **海關鐵律** : 遇終端長字串截斷，嚴禁嘗試單行長命令！強制改由 VS Code 新建檔案存檔，終端只敲極短純指令。

### 【§3.4.26 編輯器檔案實體寫入與終端命令分離天條】
* **海關鐵律** : 編輯器貼上存檔後，終端機僅且只執行 `python <file>.py`，命令與代碼物理隔離。

### 【§3.4.27 PowerShell 命令列 & 符號解析衝突出錯禁令】
* **海關鐵律** : 嚴禁在 PowerShell 單行命令中包含裸露 `&` 符號！一律回歸獨立腳本檔案處理。

### 【§3.4.28 跨軌道字典合約雙向鍵名安全取值天條】
* **海關鐵律** : 測試斷言一律採用相容鍵名取值：`r.get('damping_scalar', r.get('damping', 1.0))`。

### 【§3.4.29 Python 模組動態 Import 磁碟快取陷阱與直接執行優先天條】
* **海關鐵律** : 嚴禁在建構腳本內直接 import 執行測試！必須透過 subprocess 啟動全新子進程或由終端直接執行。

### 【§3.4.30 PowerShell 環境與 Python 互動環境混淆禁止天條】
* **海關鐵律** : 未見 `>>>` 提示符號前，PowerShell 嚴禁裸敲 Python 語法，一律以 `python <file>.py` 驅動。

### 【§3.4.31 PG-MOD-07 Step 3 閉環驗收安全覆寫與鍵名防禦天條】
* **海關鐵律** : 雙向鍵名完整防護，改由獨立建構腳本實體覆寫與子進程驗收。

### 【§3.4.32 PowerShell 冒號運算子辨識崩潰與命令列絕對純淨天條】
* **海關鐵律** : 全面落實 File-First（檔案直寫優先），終端機只執行無參數乾淨指令。

### 【§3.4.33 Python 多行字串嵌套 Markdown 反引號語法撕裂禁令】
* **海關鐵律** : 動態生成白皮書時，反引號採安全字元拼接或獨立寫入，保持編輯器 0 紅字。

### 【§3.4.34 跨模組轉進之工作目錄落差與絕對路徑定位天條】
* **海關鐵律** : 跨模組轉進一律優先切換目錄（`cd`），或指令標配實體絕對路徑。

### 【§3.4.35 字串陣列生成單雙引號跳脫撕裂與純英文 ASCII 輸出天條】
* **海關鐵律** : 避免 f-string 嵌套反斜線引號，改用標準字串拼接，終端輸出維持純 ASCII 英文。

### 【§3.4.36 PowerShell 命令列小於號與及號保留運算子解析崩潰天條】
* **海關鐵律** : 全面廢止終端傳遞含 `&`、`<`、`>` 長字串，回歸 File-First 實體檔案寫入。

### 【§3.4.37 統帥專屬極簡兩步走標準施工天條 (File-First Fast Track)】
* **海關鐵律** : 嚴禁命令列塞長字串；一律「VS Code 存實體檔案 ➔ 終端機敲極短 python 指令」！

### 【§3.4.38 白皮書四圖一表無損完整落盤天條】
* **海關鐵律** : 規格白皮書必須 100% 滿血包含「圖一拓撲、圖二時序、圖三狀態、圖四邊界、表一矩陣」，嚴禁閹割版入庫。

### 【§3.4.39 全域賽事 SOLO 參賽權限前置海關檢驗天條 (Solo-First Sovereignty Mandate)】
* **海關鐵律** :
  1. Step 0 賽事前置審查必須首要檢核參賽資格（Eligibility）。
  2. 強制綁定企業夥伴身分、強制企業信箱、或不支援 Solo 參賽之賽事，一律拒絕報名！
  3. 堅持 🎖️ Solo HITL Sovereign Brain（統帥唯一終審、單人出征、自動化雙軌交付）最高主權！
""".format(timestamp=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

# 2. 提煉要升級至 L2 (資產大總表) 的 Match 3 賽事資產指針
L2_REGISTRY_ENTRY = """
### PG-TOURNAMENT-MATCH3 :: OpenCode Match 3 AgentWorkflow (完全體封頂)
* **實體路徑** : 01_賽事專區/202610_OpenCode_Match3_AgentWorkflow/
* **白皮書** : docs/SPEC_01_AgentWorkflow.md (滿血四圖一表)
* **簡報 PDF** : docs/SLIDES_PRESENTATION.pdf (10-Page Pure English ISO-32000)
* **封面主視覺** : assets/cover_image.png (16:9 1920x1080 Borderless)
* **雙軌核心** : src/core/orchestrator.py x src/core/state_machine.py
* **四大門禁** : tests/test_workflow_closure.py (100% PASS)
* **驗收狀態** : [ PRODUCTION READY & RULE 65 COMPLIANT ]
"""

def promote_memory():
    print(f"[*] Starting Three-Tier Memory Promotion to SSOT: {MOTHER_ROOT}")
    
    # 昇華至 L3: AGENTS.md
    agents_file = MOTHER_ROOT / "AGENTS.md"
    if agents_file.exists():
        content = agents_file.read_text(encoding="utf-8")
        if "§3.4.39" not in content:
            agents_file.write_text(content + L3_CODEX_DECREES, encoding="utf-8")
            print(f"[L3 PROMOTED] Appended 17 Decrees into AGENTS.md: {agents_file}")
        else:
            print("[L3 INFO] AGENTS.md already contains latest codex.")
            
    # 登記至 L2: GLOBAL_ELEMENTS_REGISTRY.md
    registry_file = MOTHER_ROOT / "GLOBAL_ELEMENTS_REGISTRY.md"
    if registry_file.exists():
        reg_content = registry_file.read_text(encoding="utf-8")
        if "PG-TOURNAMENT-MATCH3" not in reg_content:
            registry_file.write_text(reg_content + "\n" + L2_REGISTRY_ENTRY, encoding="utf-8")
            print(f"[L2 PROMOTED] Appended Match 3 Assets into GLOBAL_ELEMENTS_REGISTRY.md: {registry_file}")
        else:
            print("[L2 INFO] GLOBAL_ELEMENTS_REGISTRY.md already registered.")

    # 同步回存 L1: handoff.md (保持最新交接狀態)
    handoff_file = MOTHER_ROOT / "handoff.md"
    if handoff_file.exists():
        h_content = handoff_file.read_text(encoding="utf-8")
        if "§3.4.39" not in h_content:
            handoff_file.write_text(h_content + "\n\n" + L3_CODEX_DECREES, encoding="utf-8")
            print(f"[L1 SYNCED] Synced latest memory into handoff.md: {handoff_file}")

    print("\n[✔] THREE-TIER MEMORY PROMOTION COMPLETE - PERMANENTLY SEALED IN MOTHER REPO!")

if __name__ == "__main__":
    promote_memory()