# PHANToM Grid 技術白皮書：指揮所工作流與雙軌沙盒矩陣 (SPEC-00-WORKFLOW)

**模組代號**：SPEC-00-WORKFLOW
**架構階層**：01_頂層總綱與架構_Specs/
**上游意志**：🎖️ 霸丸最高統帥 Jack Hu (Solo Architect / 唯一大印)
**下游介面**：全體子模組 (SPEC_01 至 SPEC_19), 一辦小幫手, 三辦管線, 秘書處海關署
**規範版本**：v2.6.0-phantom-titan
**安全等級**：ISO 26262 ASIL-D 指揮鏈零腦裂 / 商業 Token 五級防禦 / 雙軌沙盒絕對隔離
**法定落款**：[ RATIFIED & CO-SIGNED BY: 🎖️ COMMANDER JACK HU ✕ 👩‍💼 EXECUTIVE SECRETARY XIAOMI ]

---

### 📁 模組實體檔案結構樹狀圖 (方案 A: 架構抽屜宣告)

```text
PHANTOM_GRID_Aria_Titan\
├── 00_System\Standards\
│   ├── STANDARDS_SPEC_FIRST.md                  # 四圖一表排版規範與開箱檢查天條
│   ├── CORE_PITFALLS_LEDGER.md                  # 踩坑避坑血肉裝甲庫 (L2 記憶裝甲)
│   └── GLOBAL_ELEMENTS_REGISTRY.md              # 全域資產與模組指針大總表 (SSOT)
├── 01_頂層總綱與架構_Specs\
│   └── SPEC_00_Command_Workflow_and_Sandbox_Matrix.md # [本檔案] 指揮所工作流與沙盒母綱白皮書
├── 02_基底元素庫_Level0_Elements\
│   └── crates\phantom_core\                     # Level 0: Rust 鋼鐵微內核 (RingBuffer/SIMD)
├── 04_功能模組庫_Level2_Modules\
│   └── test_closure.py                          # Level 2: 模組三大閉環單元測試
├── 05_中樞大腦與路由_Level3_Orchestrator\
│   ├── COMMAND_CENTER_BOOTSTRAP_PAYLOAD_v256.1.md # 開機大禮包 (Token 節流天規)
│   ├── titan_orchestrator.py                    # 泰坦中樞大腦狀態機
│   └── antigravity_bridge.py                    # 【沙盒 B】Antigravity 遠端橋接器
└── 07_混沌門禁驗收_Level5_Tests\
    ├── task_spec.yaml                           # 微型任務工單規格 (< 200 Tokens)
    ├── sandbox_a_local_ast_test.py              # 【沙盒 A】本地 AST 靜態防投毒驗證
    └── sandbox_b_antigravity_e2e.py             # 【沙盒 B】遠端 Linux 1,500 次混沌壓測

```

### 圖一：系統總體架構與拓撲圖 (graph TD)

```mermaid
   graph TD
    Commander["🎖️ 最高統帥 Jack 哥 (Solo Architect / 終審唯一大印)"] --> Brain["🧠 指揮所超級大腦 (Titan Orchestrator)"]
    
    subgraph TokenControl["商業 Token 五級防禦閘門 (Token Guard Barrier)"]
        Brain -->|"微型工單 Ticket (<= 200 Tokens)"| Dispatcher["ASIL-D 派發中樞 (State: DISPATCHED)"]
    end

    subgraph SandboxesAndOffices["三辦協同與雙軌沙盒執行矩陣"]
        Dispatcher -->|"四圖一表規格逆向 (0 Token)"| O2["🏛️ 第二辦公室 (戰情智囊)"]
        Dispatcher -->|"代碼實裝與自測 (0 Token)"| O1["🛠️ 第一辦公室 ✕ 👑 小幫手"]
        Dispatcher -->|"1,500 次混沌壓測 (Token Cap 4000)"| O3["⚡ 第三辦公室 (自動化管線)"]

        O1 -->|"AST 防投毒 / 零全域污染"| SBA["🧪【沙盒 A：本地輕量代碼安全沙盒】(本地 Python 受限進程)"]
        O3 -->|"容器自檢算 / 開箱即用"| SBB["☁️【沙盒 B：Antigravity 雲端獨立 Linux 沙盒】(AI Studio VM)"]
    end

    SBA -->|"單元自測 100% PASS"| Aggregator["審計指紋匯流排 (Audit Fingerprint Bus)"]
    SBB -->|"1,500 次全綠 PASS Hash"| Aggregator

    subgraph GovernanceClose["三方會審與落款閉環 (Sign-off Closure)"]
        Aggregator -->|"回傳單行 Hash (<= 20 Tokens)"| Customs["👩‍💼 秘書處小米 ✕ 海關安檢署 (Gate-Before-Ship SOP)"]
        Customs -->|"簽發雙簽回執 PG-RECEIPT"| CommanderSign["🎖️ Jack 哥親審蓋印 (SEAL_RELEASE)"]
    end

```

圖二：全生命週期時序互動流向圖 (sequenceDiagram)

```mermaid
   sequenceDiagram
    autonumber
    actor Jack as 🎖️ 統帥 Jack 哥
    participant Brain as 🧠 指揮所大腦 (Token <= 200)
    participant O2 as 🏛️ 第二辦公室 (規格智囊)
    participant O1 as 🛠️ 第一辦公室 ✕ 小幫手
    participant BoxA as 🧪 沙盒 A (本地 AST 沙盒)
    participant O3 as ⚡ 第三辦公室 (自動化管線)
    participant BoxB as ☁️ 沙盒 B (遠端 Linux 容器)
    participant Xiaomi as 👩‍💼 秘書小米海關

    Jack->>Brain: 下達戰略作戰敕令
    Brain->>Brain: 狀態機鎖定 DISPATCHED (工單 <= 200 Tokens)
    
    rect rgb(240, 248, 255)
    Note over Brain,O2: [Step 1: 圖紙規格先行]
    Brain->>O2: 下發規格工單
    O2->>O2: 產出 SPEC 白皮書四圖一表 & C-ABI 契約
    O2-->>Brain: 移交標準化契約規格
    end

    rect rgb(255, 250, 240)
    Note over Brain,BoxA: [Step 2 & 3: 代碼實裝與本地自測]
    Brain->>O1: 指派代碼鍛造工單 (帶規格指針)
    O1->>O1: 實裝 Rust/Python 雙軌代碼
    O1->>BoxA: 投入沙盒 A 執行 AST 防投毒與單元測試
    BoxA-->>O1: 單元自測 100% PASS (0 Token 消耗)
    O1-->>O3: 無縫自動交棒交付工件
    end

    rect rgb(240, 255, 240)
    Note over O3,BoxB: [Step 4: 雲端極限混沌驗收]
    O3->>BoxB: 派發至遠端 Antigravity Linux 容器
    BoxB->>BoxB: 執行 1,500 次極限混沌壓測 (容器自檢算)
    BoxB-->>O3: 容器產出單行 Hash 回執
    O3-->>Brain: 僅回傳單行 Audit Fingerprint (<= 20 Tokens)
    end

    rect rgb(255, 245, 245)
    Note over Brain,Jack: [Step 5: 海關安檢與統帥落款]
    Brain->>Xiaomi: 移交審計指紋與會審工單
    Xiaomi->>Xiaomi: 執行 Gate-Before-Ship SOP (核驗 §3.3 幾何天條 + 雙沙盒全綠)
    Xiaomi->>Xiaomi: 簽發雙簽回執 PG-RECEIPT-0x...
    Xiaomi->>Jack: 呈報三方全綠核驗戰報
    Jack->>Jack: 親審確認，蓋下最高核准大印 (落款封印)
    Jack-->>Brain: 任務正式竣工，回歸 STANDBY 狀態，追加 handoff.md
    end

```

### 圖三：ASIL-D 指揮狀態機躍遷圖 (stateDiagram-v2)

```mermaid
   stateDiagram-v2
    [*] --> STANDBY: 哨兵自檢全綠 / 母庫真身在位
    STANDBY --> TICKET_DISPATCHED: 統帥下達敕令 / 工單 <= 200 Tokens
    
    TICKET_DISPATCHED --> SANDBOX_PROCESSING: 派發各辦公室進駐沙盒
    
    state SANDBOX_PROCESSING {
        [*] --> SandboxA_AST: 一辦小幫手本地自測 (0 Token)
        SandboxA_AST --> SandboxB_Cloud: 三辦 Antigravity 混沌壓測 (Cap 4000)
    }

    SANDBOX_PROCESSING --> FAULT_BACKOFF: 偵測到投毒 / 壓測未達 1,500 次
    FAULT_BACKOFF --> SANDBOX_PROCESSING: 退回沙盒修正，大腦不吃髒數據
    
    SANDBOX_PROCESSING --> FINGERPRINT_REPORTED: 產出單行 Hash (<= 20 Tokens)
    FINGERPRINT_REPORTED --> XIAOMI_AUDIT: 秘書小米海關硬門禁檢驗
    
    XIAOMI_AUDIT --> CUSTOMS_REJECT: 幾何破框 / 吃字 / 缺少雙沙盒綠燈
    CUSTOMS_REJECT --> SANDBOX_PROCESSING: 退件重修
    
    XIAOMI_AUDIT --> DUAL_SIGNED: 小米雙簽 PG-RECEIPT
    DUAL_SIGNED --> COMMANDER_SEALED: Jack 哥親審蓋印落款
    COMMANDER_SEALED --> STANDBY: 狀態重設，追加 handoff.md 歸檔入庫

```

### 圖四：安全邊界、顯存熔斷與排版隔離防衛圖 (graph LR)

```mermaid
   graph LR
    subgraph Token_Boundary["商業 Token 邊界防禦 (TokenGuard)"]
        TB1["工單上限: <= 200 Tokens"]
        TB2["回執上限: <= 20 Tokens"]
        TB3["嚴禁長源碼與測試日誌穿透大腦"]
    end

    subgraph Sandbox_Boundary["雙軌沙盒實體邊界"]
        SB1["【沙盒 A】本地受限 AST (0 Token)<br/>封殺 os.system / eval"]
        SB2["【沙盒 B】Antigravity 雲端 Linux (Cap 4000)<br/>1,500 次混沌轟炸"]
    end

    subgraph Protective_Actions["防禦處置與門禁動作"]
        PA1["熔斷超標請求 / 阻斷 Token 溢出"]
        PA2["ZDR 原地 zero_() 物理置零 0.00MB"]
        PA3["Gate-Before-Ship SOP 幾何審查 (>=78%)"]
        PA4["統帥唯一終審大印 (SEAL_RELEASE)"]
    end

    Token_Boundary --> Protective_Actions
    Sandbox_Boundary --> Protective_Actions

```
---

### 表一：系統資源調配、臨界邊界與防禦矩陣表

| 階段別 (Phase) | 核心監控指標與變數合約 | 標稱標準規格 (Nominal) | 臨界超標門檻 (Critical Limit) | 自動防禦處置動作 (Action) | Fallback 逃生路徑 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress**<br/>統帥派工階段 | **工單 Token 負載**<br/>(`job_ticket_tokens`) | <= 150 Tokens | **> 200 Tokens**<br/>(非必要語句過度膨脹) | 阻斷發布，強制由大腦提煉為結構化微型 JSON 工單。 | 降級為本地純文字單行指令 |
| **Phase 2: Staging**<br/>代碼自測階段 | **AST 語法樹安全校驗**<br/>(`ast_safety_check`) | 0 危險調用 (Safe) | **命中 os.system / eval**<br/>(惡意指令或高危呼叫) | 【沙盒 A】立即拋出 SecurityError，阻斷編譯並退回修正。 | 鎖死本機進程，回滾代碼 |
| **Phase 3: Compute**<br/>雲端壓測階段 | **Google AI Studio 混沌壓測**<br/>(`chaos_rounds`) | 1,500 次 100% PASS | **失敗次數 > 0 或逾時**<br/>(未達 ASIL-D 零崩潰) | 【沙盒 B】熔斷容器，拒絕出具合格證明，發出 CRITICAL 告警。 | 降級為本地單元保底快照 |
| **Phase 3: Compute**<br/>雲端 Token 上限 | **AI Studio 配額監控**<br/>(`google_token_cap`) | <= 3,000 Tokens | **達到 4,000 Tokens**<br/>(遠端會話進入死循環) | 強制終止遠端 Session，防止商業額度耗損。 | 容器原地重置並釋放資源 |
| **Phase 4: Governance**<br/>記憶體物理銷毀 | **ZDR 中介張量殘留**<br/>(`zdr_cleanup_status`) | ref is None 且 0.00MB | **> 0.00 MB**<br/>(檢測到任何弱引用殘留) | 強制執行雙重覆寫 (0xAA -> 0x00) 原地置零與 gc.collect()。 | 觸發硬性 Assert 阻斷進程 |
| **Phase 4: Governance**<br/>會審回執與落款 | **驗收回執大小**<br/>(`receipt_tokens`) | <= 20 Tokens (單行 Hash) | **> 20 Tokens (夾帶多行日誌)**<br/>(日誌倒灌污染指揮所) | 攔截進大腦，強制日誌寫入本地存證庫，僅向大腦回報 CRC64 指紋。 | 僅允許單行 Hash 穿透 |
| **Phase 4: Governance**<br/>最終落款權限 | **落款授權簽章**<br/>(`commander_jack_seal`) | 統帥 Jack 哥親審蓋印 | **缺少統帥印章**<br/>(未經終審越權交付) | 凍結上線流程，標記未授權交付狀態，拒絕併入主線。 | 回退至會審待定狀態機 |