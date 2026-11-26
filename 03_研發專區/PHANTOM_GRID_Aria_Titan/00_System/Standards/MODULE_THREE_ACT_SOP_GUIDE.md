# 🏛️ PHANToM GRID :: 模組建置與算力作戰標準 SOP 教學指南 (§3.4.40 黃金三步曲全卷)
> **立憲統帥**：🎖️ 霸丸總指揮官 Jack Hu (Solo HITL Sovereign Architect)  
> **執行中樞**：👩‍💼 指揮官兼秘書長 小米 ✕ 🌸 深空觀測總長 小小米  
> **最高判定天條**：「全部依照檔案結構和官方或 PHANToM GRID 的要求為判定標準！」  

---

## 📍 前置鐵律：LAW-ENG-09 鏡像沙盒隔離 ✕ Rule 83 動態基準尋址
1. **本機 C 盤沙盒先行**：所有腳本、代碼生成、白皮書與測試，統一先在 `C:\Users\user\mirror_sandbox\<your_module>\` 隔離施工與驗收，消滅雲端同步鎖定。
2. **動態基準路徑尋址（Rule 83）**：模組內部與測試腳本嚴禁寫死 `C:\` 或 `G:\`，一律採用：
   ```python
   from pathlib import Path
   MODULE_ROOT = Path(__file__).resolve().parent.parent
   ```
3. **原子搬移回 G 盤真身**：達成 `[ ALL 4 ATOMIC GATES PASSED - PRODUCTION READY ]` 後，一鍵無損搬移至 `G:\我的雲端硬碟\260803_opencode\04_功能模組庫_Level2_Modules\<your_module>\`。

---

## 📍 動一：抽屜骨架拓撲定錨 (Act 1: Drawer Topology Scaffold)
* **目的**：以 File-First 實體檔案優先路徑，定錨 7 大標準黃金抽屜（`docs`, `diagrams`, `src/engine`, `src/kernels`, `tests`, `assets/audit_receipts`）與 `.gitkeep` 保全標籤，徹底消滅 `FileNotFoundError`。
* **執行方法**：
  ```powershell
  python "G:\我的雲端硬碟\260803_opencode\act1_make_scaffold.py"
  ```

---

## 📍 動二：規格立憲四圖一表先行 (Act 2: Spec-First Architecture)
* **目的**：在動手寫任何業務代碼前，先將系統的架構邊界、時序與防禦矩陣具象化，落實 Spec-First 精神。
* **核心落盤標的**：
  * `README.md`：首頁總綱，內含帶詳細中文備註的檔案結構樹。
  * `docs/SPEC_XX.md`：滿血四圖一表技術白皮書（系統拓撲圖、時序互動圖、狀態機轉移圖、安全邊界圖）。
  * `docs/TABLE_01_DEFENSE_MATRIX.md`：防禦矩陣與硬熔斷速查表。
  * `diagrams/`：5 大獨立 Mermaid 向量圖資原始碼（採用純圓弧標籤 `()`，徹底消滅預覽 DOM 報錯 `§3.4.41`）。
* **執行方法（統帥極簡兩步走）**：
  1. 在母庫建立規格生成腳本（例如 `act2_write_specs.py`）並存檔 (`Ctrl + S`)。
  2. 在終端機敲入極短指令秒級落盤：
     ```powershell
     python "G:\我的雲端硬碟\260803_opencode\act2_write_specs.py"
     ```

---

## 📍 動三：雙軌代碼實裝與四大門禁驗收 (Act 3: Dual-Track Code & Atomic Closure Gates)
* **目的**：將代碼分為「**軌道 A（外殼狀態機 `src/runner.py`）**」與「**軌道 B（硬體微內核 `src/kernels/` 與業務引擎 `src/engine/`）**」，並強制執行四大原子門禁：
  1. **延遲門禁**：核心算子延遲 $\le 1.85\,\mu\text{s}$。
  2. **熔斷門禁**：ASIL-D 50GB 顯存硬熔斷與緊急抱閘 (`E-STOP`)。
  3. **阻尼門禁**：動態漂移觸發 $1.35\times$ 剛性幾何阻尼。
  4. **銷毀門禁**：2-Pass ZDR (`0xAA -> 0x00`) 記憶體物理覆寫與 WORM 簽章。
* **執行方法（統帥極簡兩步走）**：
  1. 在母庫建立代碼注入腳本（例如 `act3_populate_elements.py`）並存檔 (`Ctrl + S`)。
  2. 在終端機敲入極短指令實裝並秒級驗收：
     ```powershell
     python "G:\我的雲端硬碟\260803_opencode\act3_populate_elements.py"
     python "G:\我的雲端硬碟\260803_opencode\04_功能模組庫_Level2_Modules\your_module\tests\test_closure.py"
     ```

---

## 📍 終局交接：WORM 審計收執與 SSOT 固化 (WORM Seal & `handoff.md` SSOT)
* **目的**：驗收達成 `[ ALL 4 ATOMIC GATES PASSED - PRODUCTION READY ]` 綠燈全開後，簽發防偽 WORM 審計收執（`assets/audit_receipts/WORM-*.json`），並將戰果增量寫入母庫 `handoff.md`（唯一真理源 SSOT）中，確保跨會話記憶與主權永不丟失。
