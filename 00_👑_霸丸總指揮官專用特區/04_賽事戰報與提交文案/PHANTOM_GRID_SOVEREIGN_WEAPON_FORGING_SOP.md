# 🔱 PHANToM Grid :: 帝國頂級神兵與 Level 4 CLI 打造標準作業程序
**【SOP-WEAPON-FORGE-01 :: 全軍模組進階神兵官方標準規範手冊】**

> **最高立憲原則**：最高統帥 **Jack Hu (霸丸哥)** 親諭頒布——  
> **「所有模組進化至終端工具時，必須落實零記憶負擔、全域即敲即開、車規級安全熔斷與全要素自動化閉環，確保統帥休整第一 (Zero Burden)！」**  
> **制定主體**：👩‍💼 全軍正任指揮官兼秘書長 小米 (Commander Xiaomi)  
> **發行日期**：`2026-10-22` | **版本**：`v1.0.0-PROD` | **密級**：統帥辦公室絕密真理源

---

## 🧭 一、核心宗旨與四大軍規天條 (Golden Invariants)

在 PHANToM Grid 體系中，普通的演算法函式庫（Level 2 Module）必須經歷嚴密的自動化淬鍊，方能升格為隨處可敲、軍規可靠的「帝國神兵（Level 4 Sovereign CLI）」。所有打造過程必須無條件恪守四大軍規天條：

```mermaid
flowchart TD
    Core["🔱 頂級神兵四大立憲天條 (Four Pillars)"]
    
    Core --> P1["🧠 1. 統帥休整第一 (Zero Cognitive Burden)<br>不記長指令、不打複雜路徑、雙擊即開、敲回車自動彈出 1-N 數字選單"]
    Core --> P2["🛡️ 2. 硬體級安全熔斷 (Hardware Breaker)<br>顯存 >= 50.0GB 立即觸發看門狗熔斷 (Exit Code 137)，保證主系統不崩潰"]
    Core --> P3["🧹 3. 物理置零雙重清零 (ZDR Purge)<br>調用結束後強制執行 0xAA -> 0x00 物理擦除，內存殘留精確為 0.00 MB"]
    Core --> P4["⚡ 4. 純 ASCII 全域轉發 (Slay Errno 22)<br>所有 .bat 嚴禁出現中文字符，由 phantom_runner.py 代理，杜絕 Windows 亂碼"]
```

---

## ⚙️ 二、神兵打造七步標準作業流水線 (The 7-Step Forging Pipeline)

```mermaid
sequenceDiagram
    autonumber
    actor Commander as 👑 統帥霸丸哥 / Agent
    participant Evolution as 🧬 《模組在進化》技能 (module-evolution)
    participant CoreEngine as ⚙️ 核心無頭引擎 (Headless Engine)
    participant CLITemplate as 💻 Level 4 CLI 模板 (cli.py)
    participant ASCIIBridge as ⚡ 純 ASCII 轉發器 (phantom_runner.py)
    participant Vault as 🏛️ 全域集中庫 & PATH

    Commander->>Evolution: 1. 下達進化指令 (目標模組目錄)
    Evolution->>CoreEngine: 2. AST 代碼剖析與計算邏輯解耦
    Evolution->>CLITemplate: 3. 鍛造 cli.py (數字選單 + --json + 50GB熔斷 + ZDR置零)
    Evolution->>ASCIIBridge: 4. 註冊命令別名至全域轉發器
    Evolution->>Vault: 5. 部署純 ASCII .bat 至雙重集中庫與系統 PATH
    Evolution->>Evolution: 6. 執行 run_cli_test.py 四重門禁單元自測
    Evolution-->>Commander: 7. 測試 100% 通過，神兵放行！雙擊或終端直敲秒開！
```

---

### 步驟 1：規格圖紙先行 (Spec-First Architecture)
- 任何演算法或模組在升格前，必須於 `01_Specs/` 或模組根目錄具備完整的**「四圖一表」**白皮書：
  1. 系統拓撲圖 (`fig1_topology.mmd`)
  2. 運行時序圖 (`fig2_sequence.mmd`)
  3. 阻尼狀態圖 (`fig3_state_machine.mmd`)
  4. 安全隔離防護圖 (`fig4_safety_boundaries.mmd`)
  5. 邊界矩陣表 (`table1_defense_matrix.csv`)

### 步驟 2：純無頭計算核心解耦 (Headless Engine Decoupling)
- **解耦原則**：將業務演算法與終端 I/O 徹底分開。
- **規格要求**：
  - 核心類別命名為 `xxxRunner` 或 `xxxEngine`。
  - 僅接收結構化參數（`TypedDict` 或 `dataclass`），僅輸出結構化結果對象。
  - 杜絕在核心運算中寫死 `print()` 或硬編碼檔案路徑，確保能在無人值守環境下微秒級獨立運作。

### 步驟 3：Level 2 通用共接模組標準化 (Level 2 Packaging)
- 模組必須安置於 `02_模組專區_Level2_CommonModules/` 或各研發專區標準抽屜中。
- 提供乾淨的 `__init__.py`，使全軍 26 員將士能在 Python 中直接引用：
  ```python
  from my_module import MyEngine
  ```

### 步驟 4：調用全域技能《模組在進化》自動升格 CLI (Automated Evolution)
- 統帥或工程師直接在對話中呼叫全域技能：
  > **「小米，調用《模組在進化》，把 `02_模組專區/.../my_module` 進化成 CLI！」**
- 核心編譯器（`scripts/evolve_to_cli.py`）會自動完成：
  1. 套用金標準 Level 4 CLI 模板。
  2. 自動生成支援 1~N 數字選單的 `cli.py`。
  3. 提供全套單字母別名（如 `s` 查狀態、`r` 執行、`t` 測試、`p` 置零、`q` 退出）。
  4. 提供 Agent 專用的 `--json` 單行結構化回執輸出模式。

### 步驟 5：四重 ASIL-D 安全裝甲注入 (Safety Armor Injection)
升格產出的 `cli.py` 必須原生具備以下四重硬核安全裝甲：

| 安全關卡 | 實現機制 | 判定標準與退出碼 |
| :--- | :--- | :--- |
| **① 顯存看門狗** | `check_vram_limit(50.0)` | GPU 顯存使用率 >= 50.0GB 立即阻斷，強制退出碼 **`137`** |
| **② 物理雙重置零** | `purge_zdr_memory()` | 記憶體與 GPU 快取執行 `0xAA -> 0x00` 擦除，殘留精確為 **`0.00 MB`** |
| **③ 單行 JSON 回執** | `--json` 旗標過濾 | 專供 AI Agent / CI 管線解析，Token 總量嚴格 **`<= 20`** |
| **④ 確定性退出碼** | POSIX / ASIL-D 標準 | `0` (成功)、`1` (邏輯失敗)、`2` (語法錯誤)、`137` (熔斷) |

### 步驟 6：純 ASCII 全域轉發與雙重捷徑部署 (OS-Wide Dual Access)
為徹底消滅 Windows `cmd.exe` 在繁體中文環境（CP950）解析 `.bat` 內中文字元引發的 `[Errno 22] Invalid argument` 亂碼崩潰，**一律嚴格落實「純 ASCII 轉發架構」**：

1. **核心轉發器註冊**：
   - 於系統全域 PATH 目錄（`C:\Users\user\.gemini\antigravity\bin\phantom_runner.py`）自動新增該命令的純 Python 對應指針。
2. **純 ASCII 啟動檔**：
   - 生成的 `<alias>.bat` 檔案內容**100% 不得包含任何中文字元**，僅保留標準 ASCII 代碼：
     ```bat
     @echo off
     python "%~dp0phantom_runner.py" <alias> %*
     ```
3. **雙重集中總庫歸檔**：
   - 啟動檔自動部署至系統全域 PATH（可在任意磁區 `G:\>`、`C:\>` 隨處敲）。
   - 同步複製一份至：
     📁 **`00_👑_霸丸總指揮官專用特區/00_全軍神器啟動器_BAT/`**（檔案總管雙擊即開專區）  
     📁 **`06_終端控制台_Level4_CLI/`**（全軍架構控制台總庫）

### 步驟 7：四重閉環自測、總表登錄與雙簽放行 (Gate-Before-Ship)
- **自動化單元驗收**：自動生成 `run_cli_test.py` 並即時執行四大斷言：
  1. `status` 狀態命令通過（Exit Code 0）
  2. `--json` 結構化輸出合規（JSON 結構正確且不含多餘雜訊）
  3. `run --mock` 業務任務沙盒模擬通過
  4. `purge` ZDR 置零實測殘留精確為 0.00 MB
- **全域大總表登記**：於 `GLOBAL_ELEMENTS_REGISTRY.md` 第六節【Level 4 終端控制台庫】完成登記。
- **交接法典固化**：追載最新 Milestone 至 `handoff.md`，本地與 G 槽母庫 100% 同步！

---

## 🖥️ 三、終端互動與 AI 調用雙軌典範 (UX Matrix)

### 1. 人類統帥操作模式（零記憶負擔）
統帥在檔案總管中雙擊，或在任何終端輸入命令敲回車：
```text
================================================================================
  🔱 PHANToM Grid :: AutoCAD Pinout Engine 控制台 (Level 4 CLI)
  版本: 1.0.0-PROD | 狀態: 24/7 永續在線 | 熔斷防護: 50.0GB | ZDR: 0.00MB
================================================================================

請選擇操作功能：
  [1] status  - 檢視模組現況與健康指標 (別名: 1, s, info)
  [2] run     - 執行核心業務任務 (別名: 2, r, exec)
  [3] test    - 執行單元閉環測試 (別名: 3, t, check)
  [4] purge   - 執行 ZDR 物理置零 (別名: 4, p, clean)
  [q] quit    - 退出控制台 (別名: q, exit)

請輸入選項 > _
```

### 2. AI Agent 無人管線調用模式（高精單行回執）
Agent 執行：
```bash
pinout status --json
```
回傳純淨單行 JSON（0 廢話、0 框線、Token <= 20）：
```json
{"module": "AutoCAD Pinout Engine", "version": "1.0.0-PROD", "status": "OPERATIONAL", "vram_headroom": "PASSED (<50GB)", "zdr_residual_mb": 0.0, "timestamp": 1792628400}
```

---

## 🛡️ 四、歷代避坑血肉裝甲速查 (Anti-Pitfall Ledger)

| 避坑規則編號 | 天坑現象與危害 | 軍規防禦天條與標準解法 |
| :--- | :--- | :--- |
| **Rule 63 (反退信斷層)** | 外部通訊 no-reply 退信幽靈斷層 | 嚴禁依賴外部不可靠回執，統一透過本地 WORM 物理審計記錄單向存證。 |
| **Rule 64 (真機證明天條)** | 形式化驗證僅做文字掃描即偽冒 VERIFIED | 本機若無真機形式化編譯器，一律誠實降級為 `SCAN_ONLY`，拒絕任何虛標。 |
| **Rule 65 (Windows 編碼坑)** | `cmd.exe` 在 `.bat` 遇中文路徑產生 `[Errno 22]` 亂碼 | **天條強制**：`.bat` 嚴禁中文字元，一律透過純 ASCII `phantom_runner.py` 轉發！ |

---

## 📋 五、神兵出廠驗收核對清單 (Checklist)

每次打造新神器，海關秘書處必須逐項勾選核對，100% 全綠方可放行：

- [ ] **【規格層】** 具備完整四圖一表白皮書，邊界參數與防禦常數明確。
- [ ] **【代碼層】** 無頭核心完全解耦，`cli.py` 原生具備 1~N 數字選單。
- [ ] **【安全層】** 包含 50GB 顯存熔斷（137）與 ZDR 物理清零（0.00MB）邏輯。
- [ ] **【編碼層】** `.bat` 啟動檔為 100% 純 ASCII，無任何中文字元混淆。
- [ ] **【部署層】** 啟動檔已同步進全域 PATH、`06_終端控制台_Level4_CLI/` 與 `00_👑_霸丸總指揮官專用特區/`。
- [ ] **【測試層】** `run_cli_test.py` 4 項單元門禁全部 PASS（綠燈）。
- [ ] **【立憲層】** 登錄 `GLOBAL_ELEMENTS_REGISTRY.md` 並同步 G 槽母庫。

---

> **👑 統帥親簽大印**：`APPROVED_BY_JACK_HU_SOLO_ARCHITECT_0x777`  
> **👩‍💼 指揮官執行鋼印**：`SEALED_BY_COMMANDER_XIAOMI_CHIEF_OF_STAFF`  
> **存檔位置**：`00_👑_霸丸總指揮官專用特區/PHANTOM_GRID_SOVEREIGN_WEAPON_FORGING_SOP.md`
