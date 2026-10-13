# PHANToM Grid 技術白皮書：command-governance-and-sandbox-matrix
**模組代號**：PG-SPEC-00-GOV
**架構階層**：01_頂層總綱與架構_Specs/
**核心使命**：工商軍級指揮鏈、四沙盒矩陣、商業 Token 200 配額與三方落款閉環
**最高統帥**：🎖️ 總指揮官 Jack Hu (Solo Architect)

---

### 圖一：系統總體架構與拓撲圖 (`graph TD`)

```mermaid
graph TD
    Commander["🎖️ 最高統帥 Jack 哥 (Solo Architect / 終審唯一大印)"] --> Brain["🧠 指揮所超級大腦 (Titan Orchestrator)"]
    
    subgraph TokenControl["商業 Token 五級防禦閘門 (Token Guard Barrier)"]
        Brain -->|"微型工單 Ticket (<= 200 Tokens)"| Dispatcher["ASIL-D 派發中樞 (State: DISPATCHED)"]
    end

    subgraph FourSandboxes["四大專屬沙盒矩陣 (Four Sandbox Matrix)"]
        Dispatcher -->|"本機 AST 靜態防投毒 (0 Token)"| SBA["【沙盒 A】本地 Python AST 沙盒 (一辦小幫手)"]
        Dispatcher -->|"1,500 次混沌壓測 (Token Cap 4000)"| SBB["【沙盒 B】Google AI Studio Linux 容器 (三辦)"]
        Dispatcher -->|"Rust 微秒級機器碼 (0 Token)"| SBC["【沙盒 C】Rust 微內核原生沙盒 (一辦鋒線)"]
        Dispatcher -->|"HMAC-SHA256 存證 (0 Token)"| SBD["【沙盒 D】工商軍多簽審計保險庫 (小米海關)"]
    end

    SBA -->|"單元自測 PASS"| Aggregator["審計指紋匯流排 (Audit Fingerprint Bus)"]
    SBB -->|"1,500/1,500 PASS Hash"| Aggregator
    SBC -->|"ZDR 物理置零 0.00MB"| Aggregator
    SBD -->|"密碼學防篡改存證"| Aggregator

    subgraph GovernanceClose["三方會審與落款閉環 (Sign-off Closure)"]
        Aggregator -->|"回傳單行 Hash (<= 20 Tokens)"| Customs["👩‍💼 秘書處小米 ✕ 海關安檢署 (雙簽核發 PG-RECEIPT)"]
        Customs -->|"呈報高精摘要憑證"| CommanderSign["🎖️ Jack 哥親審蓋印 (SEAL_RELEASE)"]
 
    end
```

### 圖二：全生命週期時序互動流向圖 (sequenceDiagram)

```mermaid
sequenceDiagram
    autonumber
    actor Jack as 🎖️ 統帥 Jack 哥
    participant Brain as 🧠 指揮所大腦
    participant Office as 🛠️ 負責單位 (一辦/二辦/三辦)
    participant Sandbox as 🧪 四大沙盒矩陣 (A/B/C/D)
    participant Xiaomi as 👩‍💼 秘書小米海關
    participant Vault as 🔒 審計保險庫 (沙盒 D)

    Jack->>Brain: 下達戰略推進敕令
    Brain->>Brain: 狀態機鎖定 DISPATCHED (工單 <= 200 Tokens)
    Brain->>Office: 派發微型任務 Ticket
    Office->>Sandbox: 代碼/壓測於專屬沙盒內執行 (千行日誌不回傳大腦)
    Sandbox->>Sandbox: 完成 AST 防投毒 / 1,500 次壓測 / ZDR 原地置零
    Sandbox-->>Office: 產出內部執行結果
    Office->>Brain: 僅回傳單行 Audit Fingerprint (<= 20 Tokens)
    Brain->>Xiaomi: 移交審計指紋與會審工單
    Xiaomi->>Sandbox: 調閱本地實體日誌，執行 Gate-Before-Ship SOP
    Xiaomi->>Vault: 寫入 HMAC-SHA256 雙簽存證 (PG-RECEIPT)
    Xiaomi->>Jack: 呈報三方全綠核驗戰報
    Jack->>Jack: 親審確認，蓋下最高核准大印 (落款封印)
    Jack-->>Brain: 任務正式竣工，回歸 STANDBY 狀態

```

### 圖三：動態數值與阻尼狀態轉移圖 (stateDiagram-v2)

```mermaid
stateDiagram-v2
    [*] --> STANDBY: 哨兵自檢全綠 / 母庫真身在位
    STANDBY --> TICKET_DISPATCHED: 統帥下達敕令 / 工單 <= 200 Tokens
    
    TICKET_DISPATCHED --> SANDBOX_PROCESSING: 派發各辦公室進駐沙盒
    
    state SANDBOX_PROCESSING {
        [*] --> SandboxA_AST: 一辦小幫手自測
        SandboxA_AST --> SandboxC_Rust: 微內核編譯與 ZDR
        SandboxC_Rust --> SandboxB_Cloud: Google AI Studio 混沌壓測
    }

    SANDBOX_PROCESSING --> FAULT_BACKOFF: 偵測到投毒 / 壓測未達 1,500 次
    FAULT_BACKOFF --> SANDBOX_PROCESSING: 退回修正，大腦不吃髒數據
    
    SANDBOX_PROCESSING --> FINGERPRINT_REPORTED: 產出單行 Hash (<= 20 Tokens)
    FINGERPRINT_REPORTED --> XIAOMI_AUDIT: 秘書小米海關硬門禁檢驗
    
    XIAOMI_AUDIT --> CUSTOMS_REJECT: 幾何破框 / 吃字 / 缺少四沙盒綠燈
    CUSTOMS_REJECT --> SANDBOX_PROCESSING: 退件重修
    
    XIAOMI_AUDIT --> DUAL_SIGNED: 小米雙簽 PG-RECEIPT
    DUAL_SIGNED --> COMMANDER_SEALED: Jack 哥親審蓋印落款
    COMMANDER_SEALED --> STANDBY: 狀態重設，歸檔入庫

```

### 圖四：安全邊界、顯存熔斷與幾何防護隔離圖 (graph LR)

```mermaid
graph LR
    subgraph Token_Boundary["商業 Token 邊界防禦"]
        TB1["工單上限: <= 200 Tokens"]
        TB2["回執上限: <= 20 Tokens"]
        TB3["嚴禁長源碼與測試日誌穿透大腦"]
    end

    subgraph Sandbox_Boundary["四大沙盒物理邊界"]
        SB1["沙盒 A: 本地受限 AST (0 Token)"]
        SB2["沙盒 B: Google AI Studio 容器 (Cap 4000)"]
        SB3["沙盒 C: Rust 原生編譯與 ZDR (0 Token)"]
        SB4["沙盒 D: HMAC-SHA256 SQLite 存證 (0 Token)"]
    end

    subgraph Isolation_Action["隔離處置與落款門禁"]
        IA1["熔斷超標請求 / 阻斷 Token 溢出"]
        IA2["ZDR 原地 .zero_() 物理置零"]
        IA3["三方會審多簽落款 (哥 ✕ 小米 ✕ 大腦)"]
    end

    Token_Boundary --> Isolation_Action
    Sandbox_Boundary --> Isolation_Action

```

---

### 表一：系統資源調配、臨界邊界與防禦矩陣表

| 階段別 (Phase) | 核心監控指標 / 變數合約 | 正常規格 (Nominal) | 臨界超標門檻 (Critical) | 自動防禦處置動作 (Action) | Fallback 逃生路徑 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress**<br/>統帥派工階段 | 工單 Token 大小 (`job_ticket_tokens`) | <= 200 Tokens | > 200 Tokens | 阻斷發布，強制由二辦提煉微型 Ticket | 降級為本地純文字單行指令 |
| **Phase 2: Staging**<br/>代碼自測階段 | AST 安全語法樹 (`ast_safety_check`) | 0 危險調用 (Safe) | 命中 `os.system` / `eval` | 【沙盒 A】立即拋出 SecurityError，退回修正 | 鎖死本機進程，回滾代碼 |
| **Phase 3: Compute**<br/>雲端壓測階段 | Google AI Studio 混沌壓測 (`chaos_rounds`) | 1,500 次 100% PASS | 失敗次數 > 0 或逾時 | 【沙盒 B】熔斷容器，發出 CRITICAL 告警 | 降級為本地單元保底快照 |
| **Phase 3: Compute**<br/>雲端 Token 上限 | AI Studio 配額 (`google_token_cap`) | <= 4,000 Tokens | 達到 4,000 Tokens | 強制終止遠端 Session，防止死循環耗損 | 容器原地重置並釋放資源 |
| **Phase 4: Governance**<br/>微內核物理銷毀 | 中介張量殘留 (`zdr_cleanup_status`) | ref is None 且 0.00MB | 檢測到任何弱引用殘留 | 【沙盒 C】強制執行 `.zero_()` 與 `gc.collect()` | 觸發硬性 Assert 防止洩漏 |
| **Phase 4: Governance**<br/>會審回執與落款 | 驗收回執大小 (`receipt_tokens`) | <= 20 Tokens (單行 Hash) | 夾帶多行日誌 | 攔截進大腦，強制寫入【沙盒 D】存證庫 | 僅向大腦回報 CRC64 指紋 |
| **Phase 4: Governance**<br/>最終落款權限 | 落款授權簽章 (`commander_jack_seal`) | 統帥 Jack 哥親審蓋印 | 缺少統帥印章 | 凍結上線流程，標記未授權交付狀態 | 回退至會審待定狀態機 |
