# 🏛️ PHANToM Grid :: 四圖一表白皮書與全生命週期協同標準 (STD-SPEC)

> **最高立憲原則**：任何模組動工前，必須先完成 Step 1 四圖一表技術白皮書。全管線嚴格遵循五階段閉環流轉。

---

## 🎖️ 全生命週期協同作戰時序圖 (End-to-End Operational Lifecycle)

```mermaid
sequenceDiagram
    autonumber
    actor Jack as 🎖️ 統帥 Jack 哥
    participant Brain as 🧠 指揮所大腦 (Token <= 200)
    participant O2 as 🏛️ 第二辦公室 (規格智囊)
    participant O1 as 🛠️ 第一辦公室 (小幫手鋒線)
    participant BoxA as 🧪 沙盒 A (本地 AST 沙盒)
    participant O3 as ⚡ 第三辦公室 (自動化管線)
    participant BoxB as ☁️ 沙盒 B (雲端 Linux 容器)
    participant Xiaomi as 👩💼 秘書處小米 (海關安檢)

    Jack->>Brain: 下達作戰敕令 / 啟動模組
    Brain->>Brain: 狀態機鎖定 DISPATCHED (派發工單 Ticket <= 200 Tokens)
    
    rect rgb(240, 248, 255)
    Note over Brain,O2: [Step 1: 圖紙規格先行]
    Brain->>O2: 下發規格工單
    O2->>O2: 產出 SPEC 白皮書四圖一表 & C-ABI 契約
    O2-->>Brain: 移交標準化契約規格
    end

    rect rgb(255, 250, 240)
    Note over Brain,BoxA: [Step 2 & 3: 代碼實裝與本地自測]
    Brain->>O1: 指派代碼鍛造工單 (帶規格指針)
    O1->>O1: 敲出 Rust/Python 雙軌代碼
    O1->>BoxA: 投入沙盒 A 執行 AST 防投毒與單元測試
    BoxA-->>O1: 單元自測 100% PASS (0 Token 消耗)
    O1-->>O3: 自動交棒交付工件二進制包
    end

    rect rgb(240, 255, 240)
    Note over O3,BoxB: [Step 4: 雲端極限混沌驗收]
    O3->>BoxB: 派發至遠端 Antigravity Linux 容器
    BoxB->>BoxB: 執行 1,500 次極限混沌壓測 (容器自檢算)
    BoxB-->>O3: 容器產出單行 Hash 回執
    O3-->>Brain: 回傳單行 Audit Fingerprint (<= 20 Tokens)
    end

    rect rgb(255, 245, 245)
    Note over Brain,Jack: [Step 5: 海關安檢與統帥落款]
    Brain->>Xiaomi: 移交審計指紋與會審工單
    Xiaomi->>Xiaomi: Gate-Before-Ship SOP (核驗 §3.3 幾何天條 + 雙沙盒全綠)
    Xiaomi->>Xiaomi: 簽發雙簽回執 PG-RECEIPT-0x...
    Xiaomi->>Jack: 呈報三方全綠核驗戰報
    Jack->>Jack: 親審確認，蓋下最高核准大印 (RELEASE_SEAL)
    Jack-->>Brain: 任務正式竣工，回歸 STANDBY 狀態，追加 handoff.md
    end
```

---

## ⚡ 五階段標準作業程序守則 (Five-Step Standard Operating Procedure)

1. **Step 1 (圖紙規格先行)**：
   - 產出《四圖一表白皮書》（圖一拓撲、圖二時序、圖三狀態機、圖四排版隔離、表一臨界矩陣）。
   - 嚴格界定 C-ABI 介面、資料契約與表一臨界硬紅線。
2. **Step 2 (代碼雙軌實裝)**：
   - 實作軌道 B (`*_spec.py`) 與軌道 A (`*_runner.py`)。
   - 嚴禁虛擬碼或省略號，四大生命週期流水線 (`Ingress -> Staging -> Compute -> Governance`)。
3. **Step 3 (本地沙盒 A 單元閉環)**：
   - 經由 `ast_code_auditor.py` 進行 AST 語法防投毒審查。
   - 驗證標稱穿透延遲、1.35x 剛性阻尼衰減、50GB 熔斷與 ZDR 0.00MB 物理銷毀。
4. **Step 4 (雲端沙盒 B 混沌驗收)**：
   - 經由 `antigravity_bridge.py` 交付純淨資產包。
   - 容器內跑 1,500 輪極限混沌壓測，容器自檢算並僅回傳單行 Hash 回執（$\le 20\text{ Tokens}$）。
5. **Step 5 (海關雙簽與統帥大印)**：
   - 秘書處小米執行 Gate-Before-Ship SOP。
   - 核驗幾何排版天條（$\ge 78\%$ 覆蓋、銘牌保護）與雙沙盒全綠憑證。
   - 簽發 `PG-RECEIPT-0x...` 呈交 Jack 哥蓋下終審大印 `RELEASE_SEAL`，追加 `handoff.md` 回歸 `STANDBY`。
