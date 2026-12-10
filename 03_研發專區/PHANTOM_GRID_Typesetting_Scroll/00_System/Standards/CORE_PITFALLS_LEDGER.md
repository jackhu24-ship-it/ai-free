# 🩸 CORE_PITFALLS_LEDGER: 排版系統踩坑與避坑血肉裝甲庫

---

# 👑 PHANToM GRID :: 文書排版天卷專案實戰踩坑與血肉裝甲全卷 (增補版)
> **法定雙簽落款**：[ RATIFIED & CO-SIGNED BY: 🎖️ COMMANDER JACK HU ✕ 👩‍💼 EXECUTIVE SECRETARY XIAOMI ]  
> **更新時間**：2026-10-16 19:50:01 CST  
> **最高意志**：今日實戰 5 大天坑 100% 程式化落盤，海關安檢嚴格拒收同類漏洞！

---

## 🏛️ 區塊七：文書排版天卷第一與第二陣地實戰天坑 (今日實戰淬鍊)

### 坑位 37：Python 原生 bytearray 弱引用崩潰天坑 (TypeError)
- **錯誤現象**：`TypeError: cannot create weak reference to 'bytearray' object`。
- **根本病灶**：CPython 原生 bytearray 預設不具備 weakref 插槽，直接綁定弱引用必崩潰。
- **海關死卡天條**：車規級 ZDR 緩衝區必須使用封裝類別（class ZdrMemoryPool）包裝，嚴禁對原生 bytearray 直連 weakref.ref()！

### 坑位 38：PowerShell 命令列直貼 Python class 語法衝突天坑 (ParserError)
- **錯誤現象**：終端機噴出 `ParserError: MissingTypeBody (在 'class' 宣告中遺漏 'class' 主體)`。
- **根本病灶**：PowerShell 具備原生 class 語法，直接在終端貼入 Python class 代碼引發語法剖析器衝突。
- **海關死卡天條**：全面禁用終端命令列裸貼 Python 代碼，一律採用標準寫檔腳本或實體 .py 檔案調用。

### 坑位 39：Knuth-Plass 極限短行回溯「首行空結果」斷言天坑 (AssertionError)
- **錯誤現象**：短文字排版時回溯邏輯未命中段落結束點，回傳空陣列導致 `assert len(lines) >= 1` 失敗。
- **根本病灶**：輸入總長小於行寬時自然成單行，回溯若漏判 Box 會導致空回傳。
- **海關死卡天條**：斷行回溯邏輯必須強制包含「短行兜底保底防線」，確保任何非空輸入 100% 產出至少 1 行。

### 坑位 40：黑盒驗收「單詞缺乏 Glue 斷點無法折行」矛盾天坑 (AssertionError)
- **錯誤現象**：測試超長單詞時，求解器未切行導致 `assert len(lines) >= 2` 報錯。
- **根本病灶**：Knuth-Plass 以詞間 Glue 為唯一斷點，在未載入斷字詞庫前絕不撕裂單詞。
- **海關死卡天條**：窄欄極限壓測必須提供 25+ 單詞且具備空格之句子流，嚴禁以少量無空格長詞強求多行折行。

### 坑位 41：ZDR 物理置零後「同實例多輪調用屬性丟失」天坑 (AttributeError)
- **錯誤現象**：連續調用 runner 時噴出 `AttributeError: 'Runner' object has no attribute 'zdr_pool'`。
- **根本病灶**：首輪治理執行了 del self.zdr_pool 徹底刪除屬性，次輪呼叫時找不到緩衝區。
- **海關死卡天條**：ZDR 物理置零後應設為 None，並在每次 execute_pipeline 開頭實裝自動重置與弱引用重新綁定機制。