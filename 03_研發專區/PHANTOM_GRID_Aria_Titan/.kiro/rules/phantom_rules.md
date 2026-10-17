# PHANToM GRID - Kiro Agent Enforcement Rules

> **最高立憲原則**：本檔案為 Kiro AI 代理（Autopilot）之全域強制守則。代理執行任何程式碼編寫、終端指令或檔案修改時，必須 100% 遵守下列硬性不變量（Invariants）。嚴禁自由發揮或跳步實施。

---

## 1. Spec-First Protocol (四圖一表先行鐵律)
* **禁止直寫代碼 (No Vibe Coding)**：任何新功能模組開發前，必須先在對應目錄完成 Step 1 Markdown 架構技術白皮書（`SPEC_xx_*.md`），定義「四圖一表」：
  1. **圖一：系統總體拓撲圖 (System Topology)** (Mermaid `graph TD`)
  2. **圖二：全生命週期時序圖 (End-to-End Lifecycle Sequence)** (Mermaid `sequenceDiagram`)
  3. **圖三：動態數值與阻尼狀態圖 (State Dynamics & Damping Control)** (Mermaid `stateDiagram-v2`)
  4. **圖四：安全邊界與顯存熔斷圖 (Security Boundary & Memory Circuit Breaker)** (Mermaid `graph LR`)
  5. **表一：系統資源調配、臨界邊界與防禦矩陣表** (Markdown Table)
* 必須先有白皮書，方可進入 Step 2 雙軌代碼實裝（規格契約 `*_spec.py` ✕ 執行微內核 `*_runner.py`）。

---

## 2. Rust & FFI Safety (ZDR 物理銷毀與零拷貝安全)
* **ZDR (Zero-Data-Retention) 物理清零**：任何中介計算張量、共享記憶體緩衝區（SHM）、密鑰或敏感狀態，在離開計算生命週期前，必須執行 `0xAA -> 0x00` 逐位覆寫擦除，並透過 `weakref is None` 確證堆記憶體殘留嚴格等於 `0.000000 MB`。
* **零拷貝 C-ABI 穿透**：Rust 微內核與 Python / 外部驅動間通訊必須透過純 C-ABI（`#[no_mangle] extern "C"`）及指標直傳，禁止昂貴的序列化與反序列化開銷。
* **ASIL-D 確定性狀態機**：嚴守狀態轉移序列 `STANDBY -> INGRESS -> STAGING -> COMPUTING -> GOVERNANCE -> DISPATCHED / EMERGENCY_TRIP`，禁止未經安檢的狀態躍遷。

---

## 3. Script Generation & Execution (Windows UTF-8 / ASCII / Base64 安全)
* **編碼防護天條**：PowerShell / 終端執行腳本優先採用純 ASCII 或單行 Base64 編碼，防止 Windows PowerShell（特別是繁體中文 CP950 環境）產生字元截斷、語法解析失敗或物件遺失錯誤。
* **Python 終端自適應**：所有 Python 腳本頭部必須注入標準 UTF-8 標準輸出重設保護：
  ```python
  import sys
  if hasattr(sys.stdout, 'reconfigure'):
      try: sys.stdout.reconfigure(encoding='utf-8')
      except Exception: pass
  if hasattr(sys.stderr, 'reconfigure'):
      try: sys.stderr.reconfigure(encoding='utf-8')
      except Exception: pass
  ```
* **PowerShell 變數轉義**：在 `-Command "..."` 中執行 PowerShell 腳本時，所有子變數（如 `$f`、`$_`）必須嚴格反斜線轉義（`\$f`、`\$_`）或使用單引號字串，避免 PowerShell 預先展開為空字串。

---

## 4. Test Task 閉環 (三大閉環 ✕ 1,500 次混沌壓測)
* **Step 3 三大工程閉環**：
  1. **閉環一**：協議契約與數學物理公式 100% 精準對齊。
  2. **閉環二**：極限邊界與故障安全（64KB 封包上限、50GB 顯存看門狗、1.35x 剛性阻尼自適應、50ms FTTI 抱閘急停）。
  3. **閉環三**：ZDR 物理銷毀與 100 輪高壓推論連續銷毀驗證（0.000000 MB 殘留）。
* **Step 4 黑盒極限驗收**：
  - 標稱壓測（500 幀以上，P99 延遲符合預算）。
  - 混沌故障注入（突發幾何漂移、時鐘失步、感測器假訊號）。
  - 雙沙盒驗證（沙盒 A 本地 AST 防投毒 ✕ 沙盒 B 1,500 輪混沌門禁）。

---

## 5. 雙軌金庫同源覆蓋鐵律 (Dual-Vault Mirroring)
* **收工必同步**：凡任務竣工驗收時，除提交本機 Git 外，必須強制將成果完整同步至 G 槽金庫（`G:\我的雲端硬碟\260803_opencode\`），並確保所有檔案 SHA-256 100% MATCH。
* **Zero-Desktop Pollution**：桌面維持 100% 潔癖，嚴禁於桌面殘留任何暫存檔案。
