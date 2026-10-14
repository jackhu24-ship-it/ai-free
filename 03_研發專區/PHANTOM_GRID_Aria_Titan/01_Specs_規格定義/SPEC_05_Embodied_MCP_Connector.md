# PHANToM Grid 技術白皮書：embodied-mcp-connector
**模組代號**：PG-MOD-05-MCP
**架構階層**：04_功能模組庫_Level2_Modules/mcp_connector/
**上游依賴**：nexus_master_brain (SPEC_13), rust_sram_bridge (SPEC_18), flight_recorder_audit (SPEC_19)
**下游介面**：具身智能執行端 (Robot Actuators) / 外部 Agent 零拷貝調用總線
**規範版本**：v2.5.0-phantom-titan
**安全等級**：ISO 26262 ASIL-D 零腦裂架構

---

### 📁 模組實體檔案結構樹狀圖 (方案 A: 架構抽屜宣告)

```text
PHANTOM_GRID_Aria_Titan\
├── 01_頂層總綱與架構_Specs\
│   └── SPEC_05_Embodied_MCP_Connector.md         # [本檔案] 具身 MCP 連接器架構四圖一表白皮書
├── 02_基底元素庫_Level0_Elements\
│   └── mcp_rpc_protocol.py                       # Level 0: JSON-RPC 2.0 基礎原語與 64KB 負載門禁
├── 03_原子小配件_Level1_Parts\
│   └── mcp_server.py                             # Level 1: MCP Server 雙軌端點 (Stdio/SSE)
├── 04_功能模組庫_Level2_Modules\
│   └── mcp_connector\
│       ├── mcp_spec.py                           # Level 2 軌道 B: 具身協議抽象規格與工具註冊表
│       └── mcp_runner.py                         # Level 2 軌道 A: 四階段狀態機與 1.35x 剛性阻尼抑制
└── 07_混沌門禁驗收_Level5_Tests\
    └── test_mcp_e2e_isolation.py                 # Level 5: MCP 端到端黑盒壓測與 ZDR 銷毀驗收

```

## 1. 系統最高戰略意圖與架構拓撲 (System Architecture & Pipeline)

```mermaid
   graph TD
    subgraph External_Clients["[外部具身智能與調度端]"]
        Agent_A["外部調度 Agent (Claude/Gemini/GPT)"]
        Robot_HW["具身機器人本體 (Robot Actuator Master)"]
    end

    subgraph MCP_Boundary["[Level 0/1: MCP 雙通訊海關隔離層]"]
        RPC_Filter["JSON-RPC 2.0 協議解析器<br/>(單幀上限 <= 64KB)"]
        VRAM_Sentinel["50GB 顯存物理看門狗哨兵"]
    end

    subgraph Dispatcher_Core["[Level 2: 具身 MCP 工具調度中樞]"]
        Tool_Registry["MCP Tools 註冊表<br/>(phantom_anchor_query, titan_critic_eval)"]
        Damping_Arbiter["自適應剛性阻尼仲裁器<br/>(漂移 e > 0.08 ➔ 觸發 1.35x 阻尼)"]
    end

    subgraph Titan_Nexus["[Level 3: 泰坦神經大腦]"]
        Brain["Nexus Master Brain (SPEC_13)"]
    end

    subgraph ZDR_Governance["[Level 4/5: 物理銷毀與收執]"]
        ZDR_Purge["ZDR 堆記憶體物理擦除<br/>(0.000000 MB 殘留斷言)"]
        WORM_Receipt["SHA-256 不可篡改收執簽發"]
    end

    Agent_A -->|Stdio / SSE| RPC_Filter
    Robot_HW -->|Stdio / SSE| RPC_Filter
    RPC_Filter --> VRAM_Sentinel
    VRAM_Sentinel --> Tool_Registry
    Tool_Registry --> Damping_Arbiter
    Damping_Arbiter --> Brain
    Brain --> ZDR_Purge
    ZDR_Purge --> WORM_Receipt

```

## 圖二：全生命週期時序互動流向圖 (sequenceDiagram)

```mermaid
   sequenceDiagram
    autonumber
    actor External as 外部具身 Agent
    participant RMCP as MCP 服務端 (mcp_server)
    participant RGATE as 負載門禁與看門狗
    participant RCORE as 阻尼仲裁核心
    participant RZDR as ZDR 物理審計器

    External->>RMCP: 發送 tools/list 請求
    RMCP-->>External: 回傳可用具身工具清單 (JSON-RPC 2.0)

    External->>RMCP: 發送 tools/call (帶入幾何漂移參數 e)
    RMCP->>RGATE: 封包長度校驗 (Check <= 64KB)
    
    alt 封包溢出 (> 64KB)
        RGATE-->>RMCP: 拒絕存取 (PAYLOAD_TOO_LARGE)
        RMCP-->>External: 錯誤回執代碼 -32600
    else 正常請求
        RGATE->>RCORE: 調用具身幾何仲裁
        alt 漂移正常 (e <= 0.08)
            RCORE->>RCORE: 維持 1.0x 標稱傳遞
        else 漂移超標 (e > 0.08)
            RCORE->>RCORE: 強制切換為 1.35x 剛性阻尼衰減！
        end
        RCORE->>RZDR: 觸發暫存緩衝區原地置零 (.zero_())
        RZDR->>RZDR: 斷言堆記憶體殘留 = 0.000000 MB
        RZDR-->>RMCP: 簽發通關收執碼
        RMCP-->>External: 回傳仲裁結果與阻尼控制信號
    end

```

## 圖三：動態數值與阻尼狀態轉移圖 (stateDiagram-v2)

```mermaid
   stateDiagram-v2
    [*] --> STANDBY: 連接器通電 / 註冊 3 大具身工具
    
    STANDBY --> INGRESS: 接收 JSON-RPC 具身調用指令
    INGRESS --> PAYLOAD_BREACH: 封包大小 > 64KB
    PAYLOAD_BREACH --> HARD_BRAKE: ASIL-D 物理短路熔斷
    
    INGRESS --> PARSING: 封包正常 <= 64KB
    PARSING --> NOMINAL_1X: 幾何漂移 e <= 0.08
    PARSING --> DAMPED_1_35X: 0.08 < 幾何漂移 e <= 0.15
    PARSING --> CEILING_CLAMP: 幾何漂移 e > 0.15 (連續 3 幀)
    
    NOMINAL_1X --> ZDR_AUDIT: 執行物理銷毀
    DAMPED_1_35X --> ZDR_AUDIT: 執行物理銷毀
    CEILING_CLAMP --> HARD_BRAKE: 觸發安全抱閘
    
    ZDR_AUDIT --> DISPATCHED: 殘留嚴格等於 0.000000 MB
    DISPATCHED --> STANDBY: 週期完成，就緒待命
```

## 圖四：安全邊界、顯存熔斷與幾何防護隔離圖 (graph LR)

```mermaid
   graph LR
    subgraph External_Network["[外部不可信區域]"]
        Inbound["外部 RPC 呼叫 / 不可信 Prompt"]
    end

    subgraph Customs_DMZ["[海關防空洞隔離區]"]
        SizeCheck["64KB 封包硬邊界限制"]
        ASTGuard["AST 語法防投毒沙盒"]
    end

    subgraph Titan_Secured_Zone["[泰坦主權運算核心]"]
        VRAM_Ceiling["VRAM <= 50.0 GiB 防暴走硬牆"]
        Damping_Core["1.35x 剛性幾何阻尼抑制"]
    end

    subgraph Governance_Vault["[ZDR 治理與物理審計]"]
        Purge["bytearray 原地清零銷毀"]
        WORM["WORM 審計收執印章"]
    end

    Inbound --> SizeCheck
    SizeCheck --> ASTGuard
    ASTGuard --> VRAM_Ceiling
    VRAM_Ceiling --> Damping_Core
    Damping_Core --> Purge
    Purge --> WORM

```

---

### 表一：系統資源調配、臨界邊界與防禦矩陣表

| 階段別 (Phase) | 核心監測指標與變數 | 標稱標準規格 (Nominal) | 臨界超標門檻 (Critical Limit) | 自動防禦處置動作 (Action) | Fallback 逃生路徑 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress**<br/>協議通訊與海關 | **JSON-RPC 單幀大小**<br/>(`payload_size_kb`) | <= 16.0 KB | **> 64.0 KB**<br/>(封包超標溢出) | 立即熔斷拋出 -32600 錯誤，丟棄異常資料包，切斷惡意通訊。 | 返回 Invalid Request 錯誤代碼 |
| **Phase 1: Ingress**<br/>端到端延遲門禁 | **MCP 呼叫延遲 Budget**<br/>(`mcp_latency_ms`) | <= 2.0 ms | **> 5.0 ms**<br/>(通訊阻塞超時) | 標記慢查詢警告，強制切換至本地快取記憶體姿態特徵。 | 啟用本地保底幾何狀態向量 |
| **Phase 2: Staging**<br/>顯存安全天花板 | **具身運算顯存水位**<br/>(`vram_peak_gb`) | <= 45.0 GiB | **> 50.0 GiB**<br/>(觸發硬熔斷紅線) | 啟動顯存看門狗熔斷，拒絕新進工具調用請求，強制執行 GC。 | 凍結姿態並復用前一安全幀 |
| **Phase 3: Compute**<br/>幾何漂移與阻尼 | **對極幾何殘差指標**<br/>(`epipolar_drift_e`) | e <= 0.08 | **0.08 < e <= 0.15**<br/>(姿態開始漂移) | 啟動自適應剛性阻尼，強制施加 **1.35x 阻尼衰減** 縮小步長。 | 警示具身終端平滑降速 |
| **Phase 3: Compute**<br/>幾何發散抱閘 | **幾何嚴重發散**<br/>(`drift_breach_count`) | 連續漂移 < 3 幀 | **e > 0.15 連續 3 幀**<br/>(幾何破裂失控) | 觸發 ANCHOR_FREEZE 抱閘鎖死，中斷位姿更新，下發急停信號。 | 具身端切入 Emergency Hover (懸停) |
| **Phase 4: Governance**<br/>記憶體物理銷毀 | **ZDR 中介張量殘留**<br/>(`zdr_residual_quota`) | 0.00 MB<br/>(`ref is None`) | **> 0.00 MB**<br/>(`ref is not None`) | 執行雙重覆寫 (0xAA -> 0x00) 原地置零，強制 `gc.collect()` 銷毀。 | 觸發硬性 Assert 阻斷進程 |
| **Phase 4: Governance**<br/>審計鏈合法性 | **WORM 存證簽章**<br/>(`sha256_audit_seal`) | SHA-256 雜湊有效 | 雜湊校驗分叉 / 不符 | 標記回執異常，阻斷特徵交付，輸出 WORM 事故存證日誌。 | 簽發安全警報並退回待審狀態 |