# PHANToM Grid Level 2 架構白皮書通用母版（四圖一表標準壓模規範）
> **立憲守則**：恪守 Rule 122 邊界收斂律（不用照單全收、去粗取精原位壓模）✕ Spec-First 四圖一表無損完整落盤  
> **核心標準**：圖一系統總體拓撲 (graph TD) ✕ 圖二全生命週期時序 (sequenceDiagram) ✕ 圖三動態狀態與自癒轉移 (stateDiagram-v2) ✕ 圖四安全邊界與多層防禦 (graph LR) ✕ 表一全階段資源調配與防禦矩陣表  
> **通用適用場景**：所有 Level 2 新神兵壓模、桌面自動化代理、具身物理控制、車規通訊與高敏運算模組  

---

## 一、 目錄結構與頂層架構白皮書（四圖一表）鎖定落盤路徑

```plaintext
G:\我的雲端硬碟\260803_opencode\04_功能模組庫_Level2_Modules\
└── <module_name>\
    ├── ARCHITECTURE_WHITEPAPER.md     # 頂層架構白皮書 (四圖一表 100% 完整落盤)
    ├── task_spec.yaml                 # 任務與環境邊界規格宣告 (50GB熔斷 / 靜態槽位)
    ├── zdr_audit.py                   # Phase 4 ZDR 治理與 SHA-256 不可篡改審計
    ├── module_kernel.py               # 四階段微內核 (Ingress -> Staging -> Compute -> Governance)
    ├── pipeline_integration.py        # 雙流非預設 CUDA Stream 事件握手適配器
    ├── run_test_task.py               # 四大黑盒混沌壓測驗收腳本
    └── deploy_module.py               # 一鍵部署與全軍神兵註冊腳本
```

### 圖一：系統總體拓撲圖 (graph TD)

```mermaid
graph TD
    EV[Event-Driven Watchdog 背景事件監聽] --> A[Phase 1 Ingress: 輸入資料擷取與 ZDR 敏感遮罩]
    REQ[主管線 Orchestrator 指令] --> A
    A --> B{破壞性動作門禁 & 資源紅線檢查}
    B -->|高危動作/超限| X[攔截並回傳人工確認碼或熔斷例外]
    B -->|通過| C[Phase 2 Staging: 固定容量靜態槽位對齊]
    C --> D[Phase 3 Compute: 多任務/多視窗/多通道併發運算引擎]
    D --> M{Zero-Token / 靜態快取命中?}
    M -->|命中| R1[Rust 引擎 0-Token 本地快速執行]
    M -->|未命中/結構變動| R2[Free Cloud / Ollama 決策與視覺補位]
    R1 & R2 --> DIFF{狀態變更與結果差異驗證}
    DIFF -->|成功| SAVE[固化/覆寫指紋快取]
    DIFF -->|連續2次失敗| PAID[升級 Paid Cloud 深度排錯 (受Rule 274守護)]
    SAVE & PAID --> F[Phase 4 ZDR Governance: 記憶體抹除/弱引用歸零/SHA-256]
    F --> G[雙流事件握手回傳 Orchestrator]
```

---

## 二、 圖二：全生命週期時序圖 (sequenceDiagram)

```mermaid
sequenceDiagram
    autonumber
    participant WD as Watchdog / Orchestrator
    participant Kern as module_kernel (Core)
    participant Macro as Zero-Token / Fast Cache
    participant Route as Rust / Ollama / Cloud Router
    participant ZDR as zdr_audit (遮罩與清零)

    WD->>Kern: 觸發任務 (目標意圖 + 資源配額)
    Kern->>ZDR: Phase 1 執行敏感資訊遮罩與邊界防護
    ZDR-->>Kern: 回傳已脫敏合規資料
    Kern->>Macro: 查詢任務靜態特徵指紋
    alt 快取命中 (0 Token)
        Macro-->>Kern: 回傳靜態執行路徑
        Kern->>Route: Rust 引擎背景非搶佔式執行
    else 快取未命中或環境變動
        Kern->>Route: 優先呼叫 Free Cloud / 本機 Ollama
        Route-->>Kern: 回傳決策方案與動作參數
        Kern->>Route: 執行並比對狀態差異驗證 (Diff)
        alt 驗證連續 2 次失敗
            Kern->>Route: 依條件升級 Paid Cloud 深度排錯
        end
        Kern->>Macro: 驗證成功後自動固化/修復指紋
    end
    Kern->>ZDR: Phase 4 抹除暫存張量、驗證弱引用歸零、寫入 SHA-256
    ZDR-->>Kern: 回傳審計指紋
    Kern-->>WD: 回傳執行結果與狀態碼
```

---

## 三、 圖三：動態狀態與自癒轉移圖 (stateDiagram-v2)

```mermaid
stateDiagram-v2
    [*] --> WATCHING: 系統背景待命
    WATCHING --> INGRESS_REDACTED: 接收指令或偵測系統事件，完成 ZDR 遮罩
    INGRESS_REDACTED --> SAFETY_BLOCKED: 命中高危操作或破壞性動作門禁
    INGRESS_REDACTED --> MACRO_ZERO_TOKEN: 命中本地靜態快取/巨集 (0 Token)
    INGRESS_REDACTED --> AI_FREE_OLLAMA: 未命中快取或環境特徵改變
    MACRO_ZERO_TOKEN --> DIFF_VERIFY: Rust 背景執行完成
    AI_FREE_OLLAMA --> DIFF_VERIFY: 取得執行結果並提交
    DIFF_VERIFY --> SELF_HEAL_SAVE: 驗證通過，固化或更新指紋
    DIFF_VERIFY --> AI_FREE_OLLAMA: 第 1 次驗證失敗，觸發自癒重定位
    DIFF_VERIFY --> AI_PAID_ESCALATE: 連續 2 次失敗，升級 Paid Cloud
    DIFF_VERIFY --> BORROW_RESOURCE_REQ: 特殊環境需短暫借用外部資源
    AI_PAID_ESCALATE --> SELF_HEAL_SAVE: 排錯成功並覆寫快取
    SELF_HEAL_SAVE --> ZDR_CLEANUP: 進入記憶體清零與 SHA-256 落盤
    BORROW_RESOURCE_REQ --> ZDR_CLEANUP: 回傳借用請求狀態碼並清理
    SAFETY_BLOCKED --> [*]: 等待人工確認或終止
    ZDR_CLEANUP --> WATCHING: 歸零完成，回到待命態
```

---

## 四、 圖四：安全邊界與多層防禦隔離圖 (graph LR)

```mermaid
graph LR
    subgraph Ingress_Surface[輸入與外部環境層]
        IN1[外部輸入資料流]
        IN2[多通道並行來源]
        EV1[系統事件流]
    end
    subgraph Security_Gate[Phase 1 安全與隱私邊界]
        PII[ZDR 敏感個資遮罩器]
        RISK[破壞性動作硬熔斷門禁]
        MEM[AdaptiveResourceGuard 50.0GB 紅線]
    end
    subgraph Compute_Router[Phase 3 分級算力域]
        RUST[Rust 0-Token 本地快速執行]
        LOCAL[Free Cloud / Ollama 本地視覺補位]
        PAID[Paid Cloud 終極排錯 (受Rule 274嚴格守護)]
    end
    subgraph ZDR_Vault[Phase 4 ZDR 治理域]
        SCRUB[記憶體原地清零 (In-Place Zero-Fill)]
        WEAK[WeakRef 弱引用歸零斷言]
        LOG[Canonical JSON SHA-256 存證]
    end
    IN1 & IN2 & EV1 --> PII --> RISK --> MEM --> RUST --> LOCAL --> PAID --> SCRUB --> WEAK --> LOG
```

---

## 五、 表一：全階段資源調配、臨界邊界與 Fallback 防禦矩陣表

| 階段 / 子系統 | 核心職責 | 算力優先序與資源上限 | 臨界邊界條件 | 異常觸發與 Fallback 防禦機制 |
| :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress & ZDR** | 擷取輸入特徵、編號對齊、敏感欄位遮罩與高危攔截 | Rust / 本機 CPU < 2% | 密碼框、身分證、信用卡號、高危關鍵字 (刪除/格式化/確認付款/傳送) | 敏感文字強制替換為 `[REDACTED]`；高危操作直接拋出 `DestructiveActionBlockedError`，阻斷執行。 |
| **Phase 2: Static Staging** | 鎖定單批次槽位與資料規模上限 | 固定靜態容器，硬紅線 50.0 GB | 單次併發上限 N 槽位、單槽位資料量固定 | 超過靜態槽位或記憶體達 50.0 GB 立即觸發 `ResourceFuseTrippedError`。 |
| **Phase 3A: Zero-Token Macro** | 比對靜態特徵指紋，0 Token 靜默重播 | Rust 本地執行 (0 Token) | Diff 比對必須偵測到目標狀態有效變更 | 若環境改版導致路徑失效或 Diff 無變化，自動標記失效並進入自癒重定位。 |
| **Phase 3B: Tiered Router** | 意圖解析、無標籤特徵補位、多步驟排錯 | Free Cloud / Ollama → Paid Cloud | 特徵缺失切 Ollama 看圖；連續 2 次 Diff 失敗升 Paid Cloud | 遇不支援背景直接執行的舊架構，不搶主執行緒，回傳專屬請求狀態碼。 |
| **Phase 3C: Parallel & Watchdog** | 多任務併發執行與背景事件主動觸發 | ThreadPool 背景隔離，不佔前景焦點 | 監聽輪詢間隔 ≥ 50ms，CPU 佔用 < 3% | 單一任務逾時或崩潰不影響其他併發任務，隔離回報錯誤碼。 |
| **Phase 4: ZDR Governance** | 暫存資料清零、弱引用歸零驗證與 SHA-256 | 審計開銷 < 5 MB，殘留 0 Bytes | 弱引用計數必為 0，SHA-256 必為 64 字元 | 強制執行原地清空與 `gc.collect()`，寫入不可篡改 Canonical JSON 日誌。 |
