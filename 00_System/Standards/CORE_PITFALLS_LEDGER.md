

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

---

### 🏛️ §3.4.57 四圖一表「母本內嵌 ✕ 獨立圖紙抽屜」雙軌三位一體編制天條 (Rule 57: Trinity Blueprint Architecture Mandate)

> **最高立憲意志（霸丸總指揮官 Jack Hu ✕ 執行秘書 小米 2026-10-17 共同裁定法定落款）**：
> 「四圖一表是 PHANToM GRID 系統唯一地基！為杜絕第三方預覽外掛過期失效、指令撕裂與代碼無法連動之弊端，
> 全軍模組之四圖一表強制實施『母本內嵌（人讀/原生預覽）✕ 獨立圖紙抽屜（機器讀/自動化 CI/CD）』雙軌三位一體編制！
> 任何人與 Agent 嚴禁破壞母本結構，嚴禁未經雙簽自立圖表資產！」
> **[ RATIFIED & CO-SIGNED BY: 🎖️ COMMANDER JACK HU ✕ 👩‍💼 EXECUTIVE SECRETARY XIAOMI ]**

#### 一、 雙軌三位一體標準編制規範 (Trinity Drawer Schema)
1. **第一位：`SPEC_XX_模組白皮書.md`（總裝母本／人眼與 VS Code 原生預覽 SSOT）**：
   - 專供最高統帥親審與一般閱讀。
   - 嚴格鎖定開篇「方案 A 檔案樹狀圖」，接續「圖一至圖四（各自用 ```mermaid 封口並以 --- 呼吸隔離）」與「表一（頂格零縮排原生 Markdown 表格）」。
   - 完全不依賴任何 VS Code 第三方 Mermaid 外掛，直接使用 VS Code 原生 Markdown 預覽（`Ctrl + K, V`）即可秒級無失真全版渲染！
2. **第二位：`docs/blueprints/`（獨立圖紙抽屜／機器讀取與自動化資產）**：
   - 專供 CI/CD 管線、Mermaid CLI（`mmdc`）向量轉檔與測試腳本動態載入。
   - 包含四圖純原始碼：`fig1_topology_architecture.mmd`、`fig2_lifecycle_sequence.mmd`、`fig3_damping_state_machine.mmd`、`fig4_safety_boundaries.mmd`。
   - 獨立 `.mmd` 檔案嚴禁包含任何 Markdown 標題（`### ...`）與反引號圍欄（````mermaid`），開頭第一行必須頂格為純 Mermaid 原語（如 `graph TD`、`sequenceDiagram`）。
3. **第三位：`docs/blueprints/table1_resource_defense_matrix.csv`（機器合約實體）**：
   - 表一必須同時落盤為標準 UTF-8 CSV 格式，供單元測試與防禦守衛腳本直接以 `pandas` / `csv` 模組讀取臨界閾值，實現「規格門檻與代碼斷言 100% 動態聯動」！

#### 二、 海關門禁死卡標準 (Gate-Before-Ship SOP)
- 凡執行工兵（小幫手）提交新模組時：
  1. 若 `SPEC_XX.md` 缺少方案 A 樹狀圖或 Mermaid 未封口，海關直接一票否決！
  2. 若 `docs/blueprints/` 缺少對應圖紙或 `.mmd` 內混雜 Markdown 語法，海關直接攔截退件！
  3. 若測試腳本（`test_closure.py`）未動態對齊表一 CSV 數值者，嚴禁宣告 PASS！
---

### 🏛️ §3.4.58 `.md` ✕ `.mmd` 雙副檔名語法邊界隔離防死黑天條 (Rule 58: Strict Syntax Boundary Mandate)

> **最高立憲意志（霸丸總指揮官 Jack Hu ✕ 執行秘書 小米 2026-10-17 共同裁定法定落款）**：
> 「.md 是綜合大禮盒，.mmd 是純圖紙零件！全軍嚴禁混寫語法！
> 凡在 .mmd 內混入 Markdown 標題或反引號圍欄、或在 .md 內漏掉 mermaid 盒子者，
> 視為嚴重破壞渲染管線之違紀行為，海關安檢署一律一票否決硬熔斷！」
> **[ RATIFIED & CO-SIGNED BY: 🎖️ COMMANDER JACK HU ✕ 👩‍💼 EXECUTIVE SECRETARY XIAOMI ]**

#### 一、 雙副檔名剛性編輯邊界鐵律 (Syntax Isolation Invariant)
1. **獨立圖紙 `.mmd` 檔案（專供機器讀取與自動化轉向量圖）**：
   - **嚴格純淨性**：第一行必須頂格書寫純 Mermaid 關鍵字（如 `graph TD`、`sequenceDiagram`、`stateDiagram-v2`）。
   - **三絕對禁令**：
     * ❌ 嚴禁包含任何 Markdown 標題（如 `# 圖一`、`### 拓撲圖`）。
     * ❌ 嚴禁使用代碼區塊圍欄（嚴禁開頭寫 ````mermaid`，嚴禁結尾打 ````）。
     * ❌ 嚴禁包含任何表格語法（`| --- |` 必須獨立存為 `.csv`）。
2. **白皮書母本 `.md` 檔案（專供人眼檢閱與 VS Code 原生開箱即看）**：
   - **開關盒子封口天則**：在 Markdown 內嵌圖表時，開頭必須為 ````mermaid`，結尾必須有 ```` 封口，並與前後文字保留空行呼吸隔離。
   - **表一獨立性**：表一必須使用標準 Markdown 表格語法（`| --- |`），絕對嚴禁將表一塞入 ````mermaid` 代碼塊內！

#### 二、 海關門禁死卡標準 (Gate-Before-Ship SOP)
- 凡執行工兵（小幫手）提交資產時，海關靜態掃描器實施以下硬熔斷：
  1. 掃描 `docs/blueprints/*.mmd`：若匹配到 `^#+` 或 `^``` `，直接判定語法死黑，退件重修！
  2. 掃描 `SPEC_XX.md`：若 Mermaid 區塊缺少閉合圍欄（Unclosed code block），直接攔截退件！

---


### 【RITFALL-42 ~ 46】好萊嶏電影級視效工業共接抽展實怘天坑入庫
> **hollywood_cinema_spec & supreme_cinema_runner &test_hollywood_closure**

1. 【PITFALL-42 工作區�.位與媥.true控活天樥】 : 跨子目匄直接偯直名注六python，直婾晬入 Errno 2 No such file or directory，強力要求Set-Location或所有指夤罴有宼整緔容路羓！
2. 【PITFALL-43 不具夦no known parent package 相對引包泡汱媕〔�胞nӚ:�����ѡ�������䃖~ߢ�3�f��3��S��ך�����r��/�"A���������3���v����r7�nӒ����̹��Ѡ���͕�Р�����ȡA�Ѡ�}}����}|��ɕͽ�ٔ�����ɕ�Ф���3�jӞ�ՙɽ�������7��������7��W��(̸��AA%Q10��Ѓ��3�j;�zۚ�/��?���G�����Zg��C��/��c��?�Z�������vG�D������������ǚ*+�2E����V��3�ךꯚR����չ��ˢ�G�Fm%��ɕ�̽=����п���vۦ���B�ф����Ͼ�3��k���"�~ߢ�3�ng�ҧ��ߖ"ۖB3����>��"������P�������ⷖ�������(и��AA%Q10��ԃ��/�:��f���S���6Ö6Úr��Ɨ�B#�3���⇖���7����vG�D��Iչ��ȃ�b����FÖ>��"�M����Ƚ	ɥ����j�Z��W�&�n�"C�Z��W�·��Ǿ�3��ߖ*o�r����f���v۞�Ӛ�	������}�չ����ͅ��˚zs���O�����(Ը��AA%Q10��؁A�ݕ�M������F��"_�ʙ5�ɵ����5�ɭ��ݻ��랺��O��҃��ӎD�胢�����3��[�ʟ��h��������ݕ�͡�������"��
랦릆˖~뢆3����D�����A��������Ӿ�3�Z�������rw������r�����ɽ������Ǣ��	�͠�A�ѡ���+�>C�Z�����'��C�2_�2��Ǧ�?��c���(