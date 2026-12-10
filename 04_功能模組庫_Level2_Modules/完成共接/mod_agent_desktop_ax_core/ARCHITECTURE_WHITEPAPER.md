# PHANToM Grid Level 2 架構白皮書：mod_agent_desktop_ax_core (V4 系統級形態)
> **模組名稱**：`mod_agent_desktop_ax_core` (自癒型原生 Rust 桌面代理核心與跨軟體 DAG 引擎)  
> **核心突破**：Rust 原生 UIA COM 介面 ✕ 跨軟體 DAG 工作流與原子回滾 (Atomic Rollback) ✕ PHANToM Grid 跨模組事件匯流排 (Event Bus) ✕ 10,000+ 節點混沌壓測引擎  
> **鎖定落盤路徑**：`G:\我的雲端硬碟\260803_opencode\04_功能模組庫_Level2_Modules\mod_agent_desktop_ax_core`  

---

## 一、 目錄結構與頂層架構白皮書（四圖一表）鎖定落盤路徑

```plaintext
G:\我的雲端硬碟\260803_opencode\04_功能模組庫_Level2_Modules\
└── mod_agent_desktop_ax_core\
    ├── rust_ax_engine\
    │   ├── Cargo.toml               # 支援零依賴離線編譯與 --features win-uia 真實 COM UIA
    │   └── src\
    │       └── main.rs              # 原生 UIA 掃描、Tree Diff、10,000+ 節點混沌壓測與 ZDR 清零
    ├── event_bus.py                 # PHANToM Grid 跨模組事件匯流排（Pub/Sub + 本地佇列）
    ├── dag_orchestrator.py          # 跨軟體 DAG 狀態機、原子回滾（Atomic Rollback）與 Rust 橋接
    ├── run_test_task_v4.py          # V4 四項黑盒驗收測試
    ├── deploy_module_v4.py          # 鎖定 G 槽路徑之一鍵部署、Rust 自動編譯與驗收腳本
    ├── ARCHITECTURE_WHITEPAPER.md   # 本架構白皮書（四圖一表）
    ├── task_spec.yaml               # 模組元數據與規格定義
    ├── zdr_audit.py                 # ZDR 物理審計與弱引用歸零
    ├── module_kernel.py             # Python 協調層與巨集自癒
    ├── pipeline_integration.py      # 雙流管線掛載與狀態機
    └── run_test_task.py             # V3 回歸驗收腳本
```

### 圖一：系統總體拓撲圖 (graph TD)

```mermaid
graph TD
    EB[PhantomEventBus 跨模組事件匯流排] -->|事件監聽與喚醒| DAG[CrossAppDAGOrchestrator 跨軟體狀態機]
    DAG -->|拓撲步驟解析| STEP1[Step A: HWND_1 數據擷取]
    DAG -->|拓撲步驟解析| STEP2[Step B: HWND_2 排版填入]
    DAG -->|拓撲步驟解析| STEP3[Step C: HWND_3 執行匯出]
    
    STEP1 & STEP2 & STEP3 --> BRIDGE{RustEngineBridge}
    BRIDGE -->|原生編譯可用| RUST[rust_ax_engine 原生 UIA / 混沌壓測]
    BRIDGE -->|未編譯回退| PY_FB[Python 輕量協調層與估算器]
    
    RUST --> UIA_COM[Windows UIAutomation COM 介面]
    RUST --> ZDR_SCRUB[ZDR in-place 記憶體物理抹除 (0 Bytes)]
    
    STEP3 -->|執行異常/失敗| RB[Atomic Rollback 逆向原子回滾機制]
    RB -->|逆序補償| UNDO_B[Undo Step B 快照還原]
    UNDO_B -->|逆序補償| UNDO_A[Undo Step A 快照還原]
    RB -->|發布回滾事件| EB
    
    STEP3 -->|全線綠燈通過| COMMIT[DAG 狀態提交 COMMITTED]
    COMMIT -->|發布就緒事件| EB
```

---

## 二、 圖二：全生命週期時序圖 (sequenceDiagram)

```mermaid
sequenceDiagram
    autonumber
    participant Client as 上層調度者 / 模組
    participant EB as PhantomEventBus (匯流排)
    participant DAG as CrossAppDAGOrchestrator
    participant Bridge as RustEngineBridge
    participant Rust as rust_ax_engine (原生 COM)
    participant HWND as Windows 視窗系統

    Client->>DAG: 提交跨軟體多步驟任務 (DAGSteps + 快照補償)
    loop 依拓撲依賴順序執行
        DAG->>Bridge: 呼叫底層元件掃描與 Invoke
        alt Rust 原生引擎在線
            Bridge->>Rust: 呼叫 rust_ax_engine (HWND, Action)
            Rust->>HWND: Windows 原生 UIA InvokePattern 毫秒級激發
            Rust->>Rust: zdr_scrub_nodes 記憶體揮發清零 (0.00MB)
            Rust-->>Bridge: 回傳狀態變更指紋與耗時 (<5ms)
        else Python 回退
            Bridge->>HWND: 執行模擬或輕量呼叫
            Bridge-->>DAG: 回傳 Fallback 狀態
        end
        DAG->>EB: 發布 dag.step.completed 事件
    end
    alt 中間某步執行失敗
        DAG->>DAG: 觸發逆序原子回滾 (Reverse Compensation)
        DAG->>HWND: 執行 Undo/還原檔案/關閉彈窗
        DAG->>EB: 發布 dag.rolled_back 事件
        DAG-->>Client: 回傳 ROLLED_BACK 狀態與清障清單
    else 全部步驟成功
        DAG-->>Client: 回傳 COMMITTED 狀態與各節點輸出
    end
```

---

## 三、 圖三：動態狀態與自癒轉移圖 (stateDiagram-v2)

```mermaid
stateDiagram-v2
    [*] --> Idle: 系統初始化與事件匯流排就緒
    Idle --> IngressParse: 接收跨軟體 DAG 工單
    
    state DAGExecution {
        IngressParse --> StepEvaluate: 拓撲節點依賴性分析
        StepEvaluate --> NativeRustDispatch: 呼叫 Rust 原生 UIA 引擎
        NativeRustDispatch --> TreeDiffCheck: 驗證視窗狀態變更指紋
        
        TreeDiffCheck --> StepSuccess: Tree Diff 比對吻合
        StepSuccess --> StepEvaluate: 推進至下一拓撲節點
        
        TreeDiffCheck --> StepFailure: 執行失敗或異常
    }
    
    state RollbackRecovery {
        StepFailure --> ReverseStackUnwind: 啟動原子補償棧 (Atomic Rollback)
        ReverseStackUnwind --> CompensatingActions: 依序執行逆向補償 (Undo/檔案還原)
        CompensatingActions --> RollbackCommitted: 桌面狀態完全復原 (零殘留)
    }
    
    StepEvaluate --> CommittedSuccess: 所有拓撲節點全綠通過
    CommittedSuccess --> ZDRMemoryPurge: 觸發 ZDR 物理銷毀
    RollbackCommitted --> ZDRMemoryPurge: 觸發 ZDR 物理銷毀
    
    ZDRMemoryPurge --> Idle: 回歸空靈待命
```

---

## 四、 圖四：安全邊界與多層防禦隔離圖 (graph LR)

```mermaid
graph LR
    subgraph BoundarySecurity [安全邊界與門禁層]
        D_GATE[Destructive Action Gate 破壞性動作攔截]
        FUSE_50G[ASIL-D 50GB 顯存熔斷守護]
        CLOUD_FUSE[Rule 274 Paid Cloud API 物理斷路器]
    end

    subgraph NativeCompute [原生計算與執行層]
        RUST_CORE[Rust 原生 UIA COM 引擎]
        CHAOS_HARNESS[10,000+ 節點混沌壓測引擎]
        DAG_ENGINE[跨軟體 DAG 狀態機與原子補償棧]
    end

    subgraph GovernanceZDR [零殘留物理防禦層]
        MEM_SCRUB[volatile 記憶體指標覆寫清零]
        WEAKREF_CLEAR[WeakRef 引用斷開與 0 Bytes 殘留]
        EVENT_BUS_JSONL[WORM 結構化本地審計日誌]
    end

    BoundarySecurity --> NativeCompute
    NativeCompute --> GovernanceZDR
```

---

## 五、 表一：全階段資源調配臨界邊界與 Fallback 防禦矩陣表

| 階段 / 指標 | 正常閾值 (Normal) | 告警/自癒閾值 (Warning/Self-Healing) | 硬熔斷臨界點 (Critical/E-STOP) | 降級/Fallback 處置策略 |
| :--- | :--- | :--- | :--- | :--- |
| **Rust 節點解析延遲** | $\le 1.85\,\mu\text{s}$ (SRAM) / $< 3\,\text{ms}$ | $3\,\text{ms} \sim 5\,\text{ms}$ (節點數 $> 10,000$) | $> 10\,\text{ms}$ 或 COM 逾時 | 喚醒 Python 輕量協調層或標記快取失效 |
| **ZDR 記憶體殘留** | **0 Bytes** (精確清零) | $> 0\,\text{Bytes}$ (觸發 volatile 覆寫) | 殘留超標即時告警 | 強制執行 `zdr_scrub_nodes` 與引用脫鉤 |
| **GPU / 系統 VRAM** | $< 12.0\,\text{GB}$ | $\ge 40.0\,\text{GB}$ (發出降頻告警) | **$\ge 50.0\,\text{GB}$** (硬紅線) | 觸發 ASIL-D 硬熔斷，中止當前管線 |
| **DAG 節點回滾深度** | 0 (無回滾，一次通過) | $1 \sim 3$ 步 (軟體卡頓重試) | 依賴環或排錯耗盡 | 觸發逆序原子回滾，清空未存檔視窗狀態 |
| **付費雲端 API 成本** | **$0.00** (熔斷 `TRIPPED`) | 偵測到付費請求 | 未經統帥授權調用 | 100% 物理攔截阻斷，阻斷商業 Token 逃逸 |
| **跨模組事件佇列** | 佇列延遲 $< 1\,\text{ms}$ | 佇列堆疊 $> 1,000$ 事件 | 佇列溢出 | 自動批次刷入 `phantom_event_bus.jsonl` |

---
*白皮書簽章：PHANToM-GRID-MOD-AGENT-DESKTOP-AX-CORE-V4-SSOT-20261129*
