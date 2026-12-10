# PHANToM GRID :: 頂層架構白皮書與規格書 (Spec Sheet)
## 模組三：Phantom_MCP_Embodied_SRE_Controller（具身 SRE 遙控與 MCP 協議中繼核心）

---

### 一、頂層架構白皮書先行 ——「四圖一表」

#### 圖一：系統總體架構與拓撲圖 (graph TD)
```mermaid
graph TD
    Client["外部客戶端 (Alexa Skill / Anthropic Claude / SRE CLI)"] -->|JSON-RPC 2.0 / MCP Protocol| IngressGate["Phase 1: Ingress Pydantic 語義與權限閘門"]
    IngressGate -->|驗證通過調用| StagingRouter["Phase 2: Staging MCP 協議分發與上下文管理 (Session Context)"]
    
    subgraph SRE_Controller_Core["Phase 3: SRE 具身中繼與自癒調度核心"]
        StagingRouter --> Tool1["Tool: get_grid_telemetry (時空度量/TPS/延遲)"]
        StagingRouter --> Tool2["Tool: inject_chaos (節點瞬斷/網絡抖動)"]
        StagingRouter --> Tool3["Tool: trigger_zdr_meltdown (硬體銷毀與自癒)"]
        StagingRouter --> Prompt1["Prompt: diagnose_manifold_anomaly"]
    end
    
    Tool1 --> Phase4Gov["Phase 4: Governance 敏感審計脫敏與存證鏈"]
    Tool2 --> Phase4Gov
    Tool3 --> Phase4Gov
    Prompt1 --> Phase4Gov
    
    Phase4Gov -->|JSON-RPC 響應| Client
    Phase4Gov -->|全時序審計日誌| CloudWatch["Amazon Alexa SRE Hub / CloudWatch Logs"]
```

#### 圖二：全生命週期時序互動流向圖 (sequenceDiagram)
```mermaid
sequenceDiagram
    autonumber
    actor Operator as SRE 運維人員 (Alexa 語音 / MCP 客戶端)
    participant Ingress as Pydantic 協議閘門
    participant ContextMgr as MCP 協議分發器
    participant Controller as SRE 具身控制中樞
    participant Kernel as 底層 PHANToM Grid 核心 (Kernel & ZDR)
    participant Governance as 脫敏與審計引擎

    Operator->>Ingress: 發送 tools/call (trigger_zdr_meltdown)
    Ingress->>Ingress: 驗證 JSON-RPC 格式與多簽/密鑰 Token
    Ingress->>ContextMgr: 分派至 SRE 執行線程
    ContextMgr->>Controller: 請求執行實體自毀與自癒指令
    Controller->>Kernel: 觸發 ZDR 物理銷毀 (mlock & clflush)
    Kernel-->>Controller: 回報銷毀耗時 (78.4ms) 與純零雜湊
    Controller->>Governance: 交付原生執行指標
    Governance->>Governance: 屏蔽底層裸記憶體位址 (脫敏處理)
    Governance->>Operator: 回傳標準 MCP ToolResult (含 85ms 自癒證書)
```

#### 圖三：動態數值與阻尼狀態轉移圖 (stateDiagram-v2)
```mermaid
stateDiagram-v2
    [*] --> MCP_LISTENING: 啟動 Stdio / SSE Transport
    MCP_LISTENING --> PROTOCOL_HANDSHAKE: 收到 initialize 請求
    
    PROTOCOL_HANDSHAKE --> READY_FOR_DISPATCH: 協議版本對齊 (2024-11-05+)
    READY_FOR_DISPATCH --> EXECUTING_TOOL: 收到 tools/call 請求
    
    EXECUTING_TOOL --> EMIT_RESULT: 調用成功且通過治理審計
    EXECUTING_TOOL --> FAULT_CONTAINMENT: 捕獲執行異常 (Chaos 超標)
    
    FAULT_CONTAINMENT --> AUTO_HEAL_DISPATCH: 觸發自動降級自癒
    AUTO_HEAL_DISPATCH --> EMIT_RESULT: 降級成功，封裝安全報告
    
    EMIT_RESULT --> READY_FOR_DISPATCH: 重置上下文，回歸熱待命
```

#### 圖四：安全邊界、顯存熔斷與幾何防護隔離圖 (graph LR)
```mermaid
graph LR
    subgraph RPC_HardLimits["安全與合規硬邊界"]
        T1["RPC 響應延遲: T ≤ 100.0 ms"]
        T2["命令白名單: 嚴格限定 3 個 Tools 與 1 個 Prompt"]
        T3["權限隔離: 物理銷毀操作強制雙因素 Token"]
        T4["敏感資訊外洩: 0% (絕對脫敏)"]
    end
    
    subgraph ProtectiveGuards["防護與封裝單元"]
        T1 -->|超標阻斷| FallbackTimeout["快速超時中斷並回退上期快照"]
        T2 -->|非法命令| JSONRPCError["回傳 -32601 Method Not Found"]
        T3 -->|權限不足| AuthDenial["回傳 -32000 Forbidden Access"]
        T4 -->|日誌輸出| MaskEngine["遮罩敏感記憶體與私鑰欄位"]
    end
```

#### 表一：系統資源調配、臨界邊界與防禦矩陣表
| 階段 (Phase) | 核心監控指標 | 正常規格 (Normal Spec) | 自動防護動作 (Auto Defense) | Fallback 逃生路徑 |
|---|---|---|---|---|
| **Phase 1: Ingress** | JSON-RPC 2.0 格式與長度 | 符合 JSON-RPC 2.0 標準，封包 $< 64\text{ KB}$ | 攔截畸形封包並回傳標準解析錯誤代碼 | 回退至空響應並拒收連線 |
| **Phase 2: Staging** | MCP 會話狀態與工具白名單 | 協議生命週期對齊，工具方法已註冊 | 拒絕未註冊工具調用 (MethodNotFound) | 回傳當前可用 Tool List 清單 |
| **Phase 3: Compute** | 工具執行時延與資源佔用 | 遙測查詢 $\le 5\text{ ms}$，混沌注入 $\le 50\text{ ms}$ | 啟動非同步協程超時熔斷限制 | 回傳本機快取遙測數據 (Cache Hit) |
| **Phase 4: Governance** | 響應內容脫敏與合規審計 | 零記憶體物理指針外洩，殘留值脫敏 | 自動遮罩 0x 開頭之實體硬體位址 | 清空除錯細節僅保留通用狀態碼 |

---

### 二、規格合約 (Specification Contract)
- **模組名稱**：`Phantom_MCP_Embodied_SRE_Controller`
- **所屬領域**：具身 SRE 遙控與 Model Context Protocol (MCP) 中繼控制中樞
- **支援標準工具 (Tools)**：
  1. `get_grid_telemetry`：獲取時空流形度量、當前 TPS、延遲與節點狀態。
  2. `inject_chaos`：手動注入混沌測試（節點斷連、網路延遲、抖動）。
  3. `trigger_zdr_meltdown`：觸發硬體級物理銷毀與 85ms 自癒流程。
- **支援診斷提示詞 (Prompts)**：
  - `diagnose_manifold_anomaly`：診斷曲率異常、漂移分析與自適應阻尼建議。
