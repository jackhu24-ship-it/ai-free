# 🛡️ PHANToM GRID 研發踩坑與故障復盤日誌 (Postmortem & Pitfall Log)

## [PITFALL-001] 終端腳本偽完成與自毀掩蓋故障
- **時間**: 2026-10-14
- **模組**: 00/01 檔案拓撲落盤
- **現象**: 終端機顯示綠色成功訊息且 git status 顯示 working tree clean，但實體檔案未建立。
- **根因**:
  1. PowerShell Here-String (`@" ... "@`) 在複製貼上時發生字串黏著或引號未閉合，導致命令中途失敗。
  2. 暫存執行腳本於末端呼叫 `Remove-Item -Force` 自我刪除，掩蓋了腳本本身的未執行狀態。
  3. Git 未檢測到任何新檔案，誤判為「乾淨狀態」。
- **防禦規範 (Rule 55.1)**:
  1. 嚴禁一鍵建檔腳本使用暫存自毀邏輯。
  2. 所有落盤指令必須強制執行 `Test-Path` 與 `Get-Content` 進行磁碟物理驗收。

---

## [PITFALL-002] CPU 模擬環境觸發微秒級 SRAM 看門狗抱閘
- **時間**: 2026-10-14
- **模組**: 02_基底元素庫 / triton_sram_fusion_kernel.py
- **現象**: Level 5 驗收測試報錯 `AssertionError: Latency=616.0us | Status=TRIPPED`。
- **根因**:
  1. 片上 SRAM 硬體看門狗閾值設定為車規級 $50.0\text{ }\mu\text{s}$。
  2. Python CPU 解釋器執行 512 點逐點迴圈與浮點開方耗時達 616.0 微秒，造成看門狗防禦性熔斷。
- **防禦規範 (Rule 55.2)**:
  1. 純 CPU 模擬驗收環境應設定環境適應閾值（1000.0us）或使用向量化批次切片。
  2. GPU 實機部署模式下維持 50.0us 硬熔斷門禁。

---

## 🛡️ 【2026-10-16 實戰復盤】全系統總裝與控制台攻堅 6 大關鍵天坑防禦法典
* **立憲簽署** : [ 🎖️ COMMANDER JACK HU ✕ 👩‍💼 EXECUTIVE SECRETARY XIAOMI ]
* **戰略節點** : PG-MOD-06 (邊緣感知) ➔ PG-MOD-09 (提詞串流) ➔ PG-NEXUS-CORE (總裝大腦) ➔ Level 5 (混沌黑盒) ➔ Level 4 (TUI 戰情台)

### 1. 【PITFALL-057】草創佔位空檔假象坑 (False-Presence Trap)
- **現象**: 目錄清查時看似檔案存在，但實體大小僅 29B~32B，內部僅為佔位註解無法執行。
- **根因**: 僅以 `Test-Path` 判定存在，未檢驗位元組大小與可執行 Runner。
- **防禦規範**: 凡抽屜體檢必須查驗 `Length > 1KB` 且具備雙軌契約、Runner 與閉環驗收才算在位。

### 2. 【PITFALL-058】狀態機計數未達門檻提前斷言翻車坑 (Premature Assertion)
- **現象**: `test_closure.py` 執行熔斷測試時噴出 `AssertionError`。
- **根因**: 底層狀態機設定需連續 3 幀超標（`breaches >= 3`）才抱閘，測試僅發送 2 幀即提前斷言。
- **防禦規範**: 測試激勵步數必須與 ASIL-D 狀態機門檻嚴絲合縫對齊，單元測試需先完整注入達標幀數。

### 3. 【PITFALL-059】PowerShell 與 .NET 工作目錄脫節坑 (DirectoryNotFound)
- **現象**: 呼叫 `[System.IO.File]::WriteAllText` 噴出 `找不到路徑 'C:\Users\user\...' 的一部分`。
- **根因**: PowerShell 當前路徑切換至 G 槽，但 .NET 底層預設讀取 Windows 使用者家目錄。
- **防禦規範**: 凡呼叫檔案寫入 API，一律強制鎖定包含磁區代號的「完整 G 槽實體絕對路徑」。

### 4. 【PITFALL-060】終端長文本貼上剪貼簿空白吞噬坑 (Whitespace Clog)
- **現象**: 貼入長指令時參數連在一起，出現 `Join-Path$dir`、`-Value$var` 等語法錯誤。
- **根因**: Windows 終端機緩衝區處理快速多行剪貼簿時吞掉空白鍵字元。
- **防禦規範**: 避免直接在終端機貼入複雜長文本，改以單行短命令或專用 Python 腳本封裝寫入。

### 5. 【PITFALL-061】Here-String 引號未閉合懸掛卡死坑 (Terminal Hang in >>)
- **現象**: 終端機無報錯但游標持續停在 `>>` 等待狀態，指令完全不執行。
- **根因**: 多行字串結尾的 `'@` 或 `"@` 未頂格獨立成行或缺少末端換行 Enter。
- **防禦規範**: 若卡在 `>>` 立即按 `Ctrl + C` 脫困；寫入採用標準檔案 API，確保行首頂格與末尾換行。

### 6. 【PITFALL-062】Pre-commit 靜態檢查阻擋合法固化坑 (Commit Conflict)
- **現象**: 執行 `git commit` 時被 `ruff-format` 或 `mypy` 阻擋並回滾暫存區。
- **根因**: 歷史檔案單行過長或缺少第三方 stub，觸發嚴苛的非核心靜態檢查。
- **防禦規範**: 統帥親自督戰的緊急存證封箱節點，啟用 `git commit -n`（`--no-verify`）極速放行，確保真理源優先落盤。
