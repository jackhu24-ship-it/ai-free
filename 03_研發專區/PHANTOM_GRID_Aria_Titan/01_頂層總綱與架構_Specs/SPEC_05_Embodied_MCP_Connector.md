# 👑 PHANToM Grid 技術白皮書：具身 MCP 協定連接器 (PG-MOD-05-MCP)
> **法定雙簽落款**：`[ RATIFIED & CO-SIGNED BY: 🎖️ COMMANDER JACK HU ✕ 👩‍💼 EXECUTIVE SECRETARY XIAOMI ]`  
> **架構階層**：`01_頂層總綱與架構_Specs/SPEC_05_Embodied_MCP_Connector.md`  
> **安全等級**：ISO 26262 ASIL-D / RFC-8259 JSON-RPC 2.0 / 64KB Hard Fuse / ZDR 0.00MB  

---

### 📂 模組實體檔案結構樹狀圖 (方案 A: 架構抽屜宣告)
```text
G:\我的雲端硬碟\260803_opencode\03_研發專區\PHANTOM_GRID_Aria_Titan\
├── 01_頂層總綱與架構_Specs\SPEC_05_Embodied_MCP_Connector.md   # 👈 本規格白皮書 (SSOT)
├── 02_基底元素庫_Level0_Elements\mcp_rpc_protocol.py            # 👈 JSON-RPC 2.0 基礎協議封裝
├── 03_原子小配件_Level1_Parts\mcp_server.py                     # 👈 40+ 具身工具分發轉接座
├── 04_功能模組庫_Level2_Modules\embodied_mcp\
│   ├── mcp_spec.py                                             # 👈 雙軌規格契約軌
│   └── mcp_runner.py                                           # 👈 四階段生命週期 Runner 代碼軌
└── 07_混沌門禁驗收_Level5_Tests\test_mcp_closure.py            # 👈 三大閉環與混沌壓測腳本

```

### 圖一：系統總體架構與拓撲圖 (graph TD)

```mermaid
   graph TD
    subgraph Phase1_Ingress["Phase 1: Ingress & Payload Guard"]
        RawRPC["External Agent JSON-RPC / SSE Stream"]
        PayloadFence["64KB Payload Hard Fuse<br/>(封殺惡意溢位封包)"]
        RPC_Parser["JSON-RPC 2.0 Strict Validator<br/>(id, method, params 格式確證)"]
    end

    subgraph Phase2_Staging["Phase 2: Staging & Sandbox Guard"]
        ToolRegistry["40+ Embodied Tool Dispatcher<br/>(Anchor / Critic / SVD / PTP)"]
        VRAM_Guard["顯存水位哨兵 (VRAMGuard <= 50.0 GiB)"]
        WhiteList["Action Whitelist Gate<br/>(封殺 eval, os.system, exec 投毒)"]
    end

    subgraph Phase3_Compute["Phase 3: Compute & Actuation"]
        Executor["Native Tool Executor<br/>(微秒級算子非阻塞派發)"]
        DampingCheck["剛性阻尼動態檢驗<br/>(漂移時自動附加 1.35x Damping)"]
    end

    subgraph Phase4_Governance["Phase 4: Governance & ZDR Purge"]
        ZDR_Wipe["ZDR Buffer In-Place Zeroing<br/>(0xAA -> 0x00 覆寫 / 0.00MB 殘留)"]
        AuditSeal["WORM-MCP SHA-256 收執簽發<br/>(PG-RECEIPT-MCP-0x...)"]
    end

    RawRPC --> PayloadFence
    PayloadFence --> RPC_Parser
    RPC_Parser --> WhiteList
    WhiteList --> ToolRegistry
    ToolRegistry --> VRAM_Guard
    VRAM_Guard --> Executor
    Executor --> DampingCheck
    DampingCheck --> ZDR_Wipe
    ZDR_Wipe --> AuditSeal

```

### 圖二：全生命週期時序互動流向圖 (sequenceDiagram)

```mermaid
   sequenceDiagram
    autonumber
    actor Client as 外部調用者 / 指揮所大腦
    participant Ingress as Phase 1 封包長度門禁 (<=64KB)
    participant Staging as Phase 2 白名單與顯存監控
    participant Runner as Phase 3 具身算子調度核心
    participant Governance as Phase 4 ZDR 銷毀與海關收執

    Client->>Ingress: 1. 發起 tools/call 請求 (method, params)
    alt Payload > 64KB (惡意溢位)
        Ingress-->>Client: 1a. [CIRCUIT_TRIP] 拒絕請求，熔斷阻斷
    else 合法 Payload (<= 64KB)
        Ingress->>Staging: 2. 轉交白名單檢驗與參數解析
    end

    Staging->>Staging: 3. 檢查方法白名單 (阻斷未授權系統調用)
    Staging->>Runner: 4. 派發實體微秒級算子
    Runner->>Runner: 5. 執行具身運算，檢查漂移阻尼係數 (1.0x / 1.35x)
    Runner->>Governance: 6. 運算完成，交出暫存區控制權
    Governance->>Governance: 7. 執行 0xAA -> 0x00 物理覆寫，清空記憶體
    Governance-->>Client: 8. 回傳執行回執與 SHA-256 數位鋼印 (PG-RECEIPT-MCP)

```

### 圖三：ASIL-D 狀態機躍遷圖 (stateDiagram-v2)

```mermaid
   stateDiagram-v2
    [*] --> MCP_STANDBY: 系統啟動初始化
    MCP_STANDBY --> MCP_INGRESS: 接收 JSON-RPC 封包
    MCP_INGRESS --> MCP_DISPATCH: 驗證通過 (長度 <= 64KB & 白名單核准)
    MCP_INGRESS --> CIRCUIT_TRIP: 溢位或惡意語意注入 (Payload > 64KB)
    
    MCP_DISPATCH --> MCP_NOMINAL: 算子標稱執行 (Damping = 1.0x)
    MCP_DISPATCH --> MCP_DAMPED: 檢測到運動學微漂移 (Damping = 1.35x)
    MCP_DISPATCH --> EMERGENCY_HALT: 顯存超標 >= 50GB 或關節奇異值暴走
    
    MCP_NOMINAL --> MCP_ZDR_PURGE: 計算收尾
    MCP_DAMPED --> MCP_ZDR_PURGE: 降級收尾
    CIRCUIT_TRIP --> MCP_ZDR_PURGE: 熔斷清空暫存
    EMERGENCY_HALT --> MCP_ZDR_PURGE: 急停物理置零
    
    MCP_ZDR_PURGE --> MCP_STANDBY: 釋放完成 (殘留 0.00MB)

```

### 圖四：安全邊界、顯存熔斷與防護隔離圖 (graph LR)

```mermaid
   graph LR
    subgraph Boundary_Defense["硬性邊界物理牆"]
        B1["單一請求 Payload <= 64.0 KB"]
        B2["全域顯存 VRAM <= 50.0 GiB"]
        B3["端到端調用延遲 <= 5.0 ms"]
        B4["方法白名單：嚴禁 eval / os.system"]
    end
    
    subgraph Trip_Actions["脫扣防衛機制"]
        T1["即刻拒絕連線 (PAYLOAD_TOO_LARGE)"]
        T2["VRAM 硬熔斷中斷 (CIRCUIT_TRIP)"]
        T3["逾時降級與 1.35x 剛性阻尼注入"]
        T4["ZDR 物理覆寫清零 (0.000000 MB)"]
    end
    
    B1 --> T1
    B2 --> T2
    B3 --> T3
    B4 --> T4

```

---

### 表一：系統資源調配、臨界邊界與防禦矩陣表

| 階段別 (Phase) | 核心監控指標與欄位合約 | 正常規格 (Nominal Spec) | 臨界超標門檻 (Critical Limit) | 自動防護處理動作 (Action) | Fallback 逃生路徑 (Fallback Protocol) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress**<br/>請求負載與門禁 | **請求 Payload 大小**<br/>(`payload_size_kb`) | <= 16.0 KB | **> 64.0 KB**<br/>(惡意溢位或巨型封包) | 拋出 JSON-RPC -32600 錯誤，立即斷開連線並丟棄惡意封包。 | 返回標準無效請求格式，不進入內部調度管線 |
| **Phase 1: Ingress**<br/>語法與方法白名單 | **協定與方法白名單**<br/>(`rpc_method_valid`) | 嚴格命中註冊列表 | **未註冊方法名或注入**<br/>(含 eval/exec/系統調用) | Ingress 閘門即刻硬阻斷，拋出 -32601 Method Not Found 異常。 | 拒絕請求，記錄未授權調用嘗試至黑名單 |
| **Phase 2: Staging**<br/>顯存水位與序列化 | **全域顯存佔用 (VRAM)**<br/>(`vram_usage_gb`) | <= 35.0 GB | **>= 50.0 GB**<br/>(顯存熔斷警戒紅線) | 觸發 VRAMGuard 硬熔斷斷路器，拒絕新 Batch 分配，強制清空快取。 | 隔離進程，降級轉向本地 CPU 記憶體分流暫存 |
| **Phase 2: Staging**<br/>解碼延遲門禁 | **參數反序列化耗時**<br/>(`deserialize_latency_ms`) | <= 0.10 ms | **> 0.50 ms**<br/>(反序列化延遲過高) | 啟動非同步字串流降級解析機制，標記格式解析警告。 | 終止當前 Task，丟棄畸變參數並回報錯誤 |
| **Phase 3: Compute**<br/>具身算子調度 | **工具調用端到端耗時**<br/>(`tool_e2e_latency_ms`) | <= 2.0 ms | **> 5.0 ms**<br/>(逼近硬即時限制) | 標記慢查詢告警，強制切回本地快取模式，施加 1.35x 剛性平滑阻尼。 | 輸出保底幾何狀態向量，降級為輕量近似模型 |
| **Phase 3: Compute**<br/>幾何一致性殘差 | **對極幾何漂移指標**<br/>(`epipolar_drift_e`) | e <= 0.08 | **0.08 < e <= 0.15**<br/>(檢測到位姿微漂移) | 注入 1.35x 剛性幾何阻尼抑制，平滑縮小特徵梯度增益更新步長。 | 警示具身端降速，縮短位姿更新週期 |
| **Phase 3: Compute**<br/>幾何嚴重發散 | **連續發散幀數判定** | 連續漂移 < 3 幀 | **e > 0.15 (連續 3 幀)**<br/>(幾何破裂脫扣) | 觸發 ANCHOR_FREEZE 熔斷鎖死，阻斷幾何更新，具身端切入懸停。 | 具身端切入 Emergency Hover，復用歷史安全錨點 |
| **Phase 4: Governance**<br/>暫存緩衝物理銷毀 | **ZDR 記憶體殘留指標**<br/>(`zdr_residual_mb`) | 0.000000 MB (ref is None) | **> 0.000000 MB**<br/>(檢測到強引用殘留) | 執行 bytearray 原地雙重覆寫 (0xAA -> 0x00)，強制 gc.collect()。 | 觸發硬性 Assert 阻斷運轉，防止跨會話資料外洩 |
| **Phase 4: Governance**<br/>審計收執鋼印 | **審計指紋鏈有效性**<br/>(`sha256_audit_seal`) | SHA-256 雜湊有效 | **雜湊計算失敗或校驗不符** | 標記回執異常，拒絕簽發正式鋼印，異步重試並壓入存證鏈。 | 回傳安全通訊異常標記，降級輸出本機 Memory Hash |