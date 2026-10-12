$targetFile = "01_頂層總綱與架構_Specs/SPEC_05_Embodied_MCP_Connector.md"

$specContent = @'
# PHANToM Grid 技術白皮書：embodied-mcp-connector
**模組代號**：PG-MOD-05-MCP
**架構階層**：03_原子小配件_Level1_Parts / 01_頂層總綱與架構_Specs
**上游依賴**：dynamic-physics-critic (PG-MOD-04), titan_orchestrator (Level 3)
**下游介面**：外部 Embodied Agent / 具身機器人運行時 / 外部 IDE MCP 客戶端
**規範版本**：v2.4.0-phantom

---

### 圖一：系統總體架構與拓撲圖 (`graph TD`)

```mermaid
graph TD
    Client["External Embodied Agent / IDE Client (MCP Client)"] --> Ingress["Phase 1: MCP JSON-RPC 2.0 Ingress & Schema Guard"]
    Transport["Stdio Pipe / SSE Stream Transport"] --> Ingress
    
    subgraph RateGate["MCP Call Rate & Payload Guard (Latency <= 5.0ms)"]
        Ingress -->|"Payload <= 64KB & Rate Valid"| Staging["Phase 2: Zero-Copy Staging & Tool Registry Pool"]
        Ingress -->|"> 64KB or Malformed Schema"| RejectTrip["Emergency Schema Rejection & Safe Drop"]
    end

    subgraph ToolDispatchEngine["Embodied Tool Routing Core (Direct FFI / Subprocess)"]
        Staging --> Dispatch["Tool Router & Deserializer"]
        Dispatch --> ToolAnchor["Tool: phantom_anchor_query (4D Spatiotemporal)"]
        Dispatch --> ToolCritic["Tool: phantom_critic_evaluate (SE3 & Drift Metric)"]
        Dispatch --> ToolVRAM["Tool: phantom_telemetry_get (VRAMGuard & FPS)"]
        ToolAnchor -.->|"Zero-Copy Pointer"| Bridge["AriaTitanRustBridge (phantom_core.dll)"]
        ToolCritic -.->|"Volatile Evaluation"| Bridge
    end

    subgraph SafetyGovernance["Phase 3: ASIL-D Quarantine & Consensus FSM"]
        Bridge --> FSM["MCP Response State Verifier"]
        FSM -->|"Nominal Metric e <= 0.08"| NominalOut["200 OK Response Envelope"]
        FSM -->|"Drift Fault e > 0.08"| DampedOut["Damped Fallback Envelope (1.35x Clamp)"]
    end

    subgraph GovernanceChain["Phase 4: Governance & ZDR Memory Barrier"]
        NominalOut --> ZDR["ZDR: Buffer In-place .zero_() & WeakRef Invalidation"]
        DampedOut --> ZDR
        ZDR --> SHA256Log["SHA-256 Audit Signature"]
        SHA256Log --> OutStream["Stdio / SSE Output Pipe to Client"]
    end
```
### 圖二：全生命週期時序互動流向圖 (sequenceDiagram)

```mermaid    
sequenceDiagram
    autonumber
    actor Client as External Embodied Agent
    participant GW as MCP Stdio/SSE Gateway
    participant Guard as Schema & Rate Guard
    participant Registry as Tool Registry & Cache
    participant Bridge as Native Rust/Python Bridge
    participant FSM as ASIL-D Response Arbiter
    participant ZDR as ZDR Engine & Logger

    Client->>GW: JSON-RPC Call: tools/call (phantom_critic_evaluate)
    GW->>Guard: 檢驗 Payload 格式與 Schema 合規性 (<= 64KB)
    Guard-->>GW: Schema 驗證合格 (HEALTHY)
    GW->>Registry: 鎖定目標工具並加載參數緩衝區

    Registry->>Bridge: 穿透調用底層 Critic 算子與幾何評估
    Bridge->>Bridge: 執行 SE(3) 漂移計算與四元數正交性校驗
    Bridge-->>FSM: 回傳評估結果指標 (漂移值 e, 延遲 < 0.05ms)

    alt 幾何誤差 e <= 0.08 (常態)
        FSM->>FSM: 封裝標準結果 JSON Envelope
    else 幾何誤差 e > 0.08 (漂移警報)
        FSM->>FSM: 介入 1.35x 剛性阻尼標記，封裝安全熔斷降級數據
    end

    FSM->>ZDR: 觸發暫存緩衝區物理抹除
    ZDR->>ZDR: 就地置零 (.zero_())，斷言 WeakRef is None
    ZDR->>GW: 簽發 SHA-256 調用指紋
    GW-->>Client: 回傳 JSON-RPC Result 回執
```
### 圖三：動態數值與阻尼狀態轉移圖 (stateDiagram-v2)

```mermaid
stateDiagram-v2
    [*] --> MCP_STANDBY: 服務器初始化 / 工具註冊表就緒
    MCP_STANDBY --> INGRESS_VALIDATE: 接收到 JSON-RPC 請求
    
    INGRESS_VALIDATE --> DISPATCH_EXEC: Payload 合規且 Tool ID 存在
    INGRESS_VALIDATE --> REJECT_ABORT: Schema 畸形 / 超出 64KB 限制 (拋出 -32600)
    
    state DISPATCH_EXEC {
        [*] --> ParameterUnpack
        ParameterUnpack --> BridgeCompute: 零拷貝指標轉接
        BridgeCompute --> LatencyAudit: 執行耗時監控 (<= 5.0ms)
    }

    DISPATCH_EXEC --> RESULT_NOMINAL: 執行成功且幾何指標 e <= 0.08
    DISPATCH_EXEC --> RESULT_DAMPED: 幾何漂移 0.08 < e <= 0.15 (自適應阻尼)
    DISPATCH_EXEC --> EXEC_FAILURE: 算子異常 / 數值溢出 (拋出 -32603)

    RESULT_NOMINAL --> GOVERNANCE_ZDR: 打包標準回執
    RESULT_DAMPED --> GOVERNANCE_ZDR: 打包阻尼降級回執
    EXEC_FAILURE --> GOVERNANCE_ZDR: 打包安全錯誤封包

    state GOVERNANCE_ZDR {
        [*] --> InPlaceZero: 抹除暫存位元組緩衝區
        InPlaceZero --> HashSeal: 生成 SHA-256 審計證明
    }

    GOVERNANCE_ZDR --> MCP_STANDBY: 串流輸出完成，釋放連線
    REJECT_ABORT --> MCP_STANDBY: 安全重置連 

```
### 圖四：安全邊界、顯存熔斷與幾何防護隔離圖 (graph LR

```mermaid 
graph LR
    subgraph ProtocolGuard["MCP 通訊協定防禦安全邊界"]
        P1["單次 Payload 上限: 64.0 KB<br/>超限立即拒絕 (-32600)"]
        P2["端到端調用延遲天花板: 5.0 ms<br/>超時強制降級熔斷"]
        P3["JSON-RPC 白名單機制: 嚴格拒絕非註冊 Method"]
    end

    subgraph DataIntegrityGuard["底層幾何與張量完整性契約"]
        D1["SE(3) 幾何漂移臨界值: e <= 0.08"]
        D2["四元數單位正交約束: abs(||q|| - 1.0) <= 1e-4"]
        D3["ZDR 物理銷毀邊界: 殘留 0.00 MB"]
    end

    subgraph IsolationActions["防禦隔離動作"]
        IA1["自適應 1.35x 剛性阻尼注入"]
        IA2["具身控制指令降級安全懸停 (Safe Hover)"]
        IA3["弱引用穿透清空與 SHA-256 雙簽存證"]
    end

    ProtocolGuard --> IsolationActions
    DataIntegrityGuard --> IsolationActions
    
```
---
### 表一：系統資源調配、臨界邊界與防禦矩陣表

| 階段別 (Phase) | 監控指標與欄位 | 正常規格 | 臨界超標門檻 | 自動防護處理動作 | Fallback 逃生路徑 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress** | 請求 Payload 大小 (`payload_size_kb`) | <= 16.0 KB | > 64.0 KB | 拋出 JSON-RPC -32600 錯誤，丟棄惡意封包 | 返回標準無效請求格式，不進入調度管線 |
| **Phase 1: Ingress** | 協定與方法白名單 (`rpc_method_valid`) | 命中註冊列表 | 任意未註冊方法名 | 拋出 -32601 Method Not Found | 拒絕請求，記錄未授權調用嘗試 |
| **Phase 2: Staging** | 參數解碼延遲 (`deserialize_latency_ms`) | <= 0.10 ms | > 0.50 ms | 啟動非同步字串流降級解析 | 終止當前 Task，記錄格式解析告警 |
| **Phase 3: Compute** | 工具呼叫端到端耗時 (`tool_e2e_latency_ms`) | <= 2.0 ms | > 5.0 ms | 標記慢查詢告警，強制切回本地快取模式 | 輸出保底幾何狀態向量 |
| **Phase 3: Compute** | 幾何一致性殘差 (`epipolar_drift_e`) | e <= 0.08 | 0.08 < e <= 0.15 | 注入 1.35x 剛性幾何阻尼抑制 | 縮小位姿更新步長，警示具身端降速 |
| **Phase 3: Compute** | 幾何嚴重漂移 (`epipolar_drift_e`) | e <= 0.08 | e > 0.15 (連續 3 幀) | 觸發 ANCHOR_FREEZE，鎖死當前幾何坐標 | 具身端切入 Emergency Hover (懸停) |
| **Phase 4: Governance** | 暫存緩衝區物理銷毀 (`zdr_cleanup_status`) | ref is None 且 0.00MB | 檢測到任何強引用殘留 | 強制調用 .zero_() 就地置零並觸發 gc.collect() | 斷言中斷當前進程，防止跨會話資料外洩 |
| **Phase 4: Governance** | 審計指紋鏈 (`sha256_audit_seal`) | SHA-256 雜湊有效 | 雜湊校驗不符 | 標記回執異常，拒絕發送正式簽章 | 回傳安全通訊異常標記 |              