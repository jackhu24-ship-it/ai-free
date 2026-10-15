# PHANToM Grid 技術白皮書：distributed-swarm-engine
**模組代號** : PG-MOD-07-SWARM
**架構階層** : 04_功能模組庫_Level2_Modules/distributed_swarm/
**上游依賴** : nexus_master_brain (SPEC_13), spatial_temporal_anchor (SPEC_04), rust_sram_bridge (SPEC_18), flight_recorder_audit (SPEC_19)
**下游介面** : 異質算力叢集 (Heterogeneous Cluster Nodes) / Solana DvP 結算合約 / 跨節點 NCCL 零拷貝調用總線
**規範版本** : v2.5.0-phantom-titan
**安全等級** : ISO 26262 ASIL-D 零腦裂架構

---

### 📁 模組實體檔案結構樹狀圖 (方案 A: 架構抽屜宣告)

```text
PHANToM_GRID_Aria_Titan\
├── 01_頂層總綱與架構_Specs\
│   └── SPEC_07_Distributed_Swarm.md                 # [本檔案] 分散式異質叢集與 DvP 共識白皮書
├── 02_基底元素庫_Level0_Elements\
│   └── swarm_nccl_protocol.py                       # Level 0: NCCL/RDMA 跨節點雙流底層通訊原語
├── 03_原子小配件_Level1_Parts\
│   ├── bft_fsm_engine.py                            # Level 1: 零腦裂拜占庭容錯 (BFT) 狀態機配件
│   └── dvp_atomic_committer.py                      # Level 1: Solana DvP 雙階段原子級結算鎖
├── 04_功能模組庫_Level2_Modules\
│   └── distributed_swarm\
│       ├── swarm_spec.py                            # Level 2 軌道一: Pydantic 幾何合約與拓撲定義
│       ├── swarm_runner.py                          # Level 2 軌道二: Triton 雙流重疊排程與四階段 Runner
│       ├── test_closure.py                          # 閉環 1: 遮蔽率 > 85% 驗證與 BFT 腦裂熔斷單元測試
│       ├── pipeline_integration.py                  # 閉環 2: 主管線掛載與 Non-Default Stream 雙流事件握手
│       └── zdr_audit.py                             # 閉環 3: Scratchpad 就地清零與 S3 審計日誌存證
└── 05_任務驗收庫_Level3_Tasks\
    └── task_pg_mod_07_swarm\
        ├── task_spec.yaml                           # Level 3 驗收: 50GB 顯存配額與 32 節點壓測規格
        └── run_test_task.py                         # Level 3 驗收: Scenario A (基準) & B (混沌腦裂) 黑盒測試

```

### 圖一：系統總體架構與拓撲圖 (graph TD)

```mermaid
   graph TD
    subgraph Client_Ingress ["外部調用端 & 閘門層 (Phase 1: Ingress)"]
        Client[Client API / Solana RPC Trigger] -->|SwarmTaskPayload| IngressGate[Pydantic V2 Ingress Validator]
        IngressGate -->|Signature Verified| TokenBucket[多簽驗證 & Token Bucket 流量閥]
    end

    subgraph Dual_Stream_Scheduler ["雙流重疊排程與跨節點引擎 (Phase 2: Staging)"]
        TokenBucket --> StreamFork[Dual-Stream Scheduler Fork]
        StreamFork -->|Task Slices| ComputeStream[CUDA Compute Stream]
        StreamFork -->|Sync Packets| CommStream[NCCL / RDMA Comm Stream]
        ComputeStream -.->|Event Record / Wait| CommStream
        CommStream --> RingBuffer[Pinned Host Memory Ring Buffer]
    end

    subgraph BFT_Consensus_Core ["拜占庭 FSM 與 DvP 原子核 (Phase 3: Compute & Settle)"]
        RingBuffer --> BFT_FSM[Byzantine FSM Engine]
        ComputeStream --> FusedOp[Triton Fused Swarm Attention]
        BFT_FSM -->|State Proposals| QuorumGate{Quorum >= 2f + 1 ?}
        QuorumGate -- Yes --> AtomicCommit[DvP Atomic Settlement]
        QuorumGate -- No (Split-Brain Risk) --> SlashBreaker[Slashing & Rollback Fallback]
        FusedOp --> AtomicCommit
    end

    subgraph Governance_ZDR ["治理、安全隔離與審計 (Phase 4: Governance)"]
        AtomicCommit --> S3Audit[S3 Append-Only State Log]
        AtomicCommit --> ZDRDestroy[ZDR Zero-Fill Scratchpad]
        SlashBreaker --> ZDRDestroy
        ZDRDestroy --> FinalAuditCommit[Audit Hash Commit & Telemetry]
    end

```

### 圖二：全生命週期時序互動流向圖 (sequenceDiagram)

```mermaid
   sequenceDiagram
    autonumber
    participant C as Swarm Client / Orchestrator
    participant GW as Pydantic Ingress Gateway
    participant DS as Dual-Stream Scheduler
    participant GPU as Triton GPU Worker (Compute Stream)
    participant NCCL as NCCL / RDMA Engine (Comm Stream)
    participant BFT as Byzantine FSM (Quorum Engine)
    participant ZDR as ZDR & Audit Governance

    C->>GW: 提交 Swarm 協同任務 (TaskSpec, Batch, Epoch, Signatures)
    GW->>GW: 驗證多簽、Payload Schema 與顯存配額預估 (< 50GB)
    GW->>DS: 派發切片任務至雙流排程佇列
    
    rect rgb(20, 30, 45)
    note right of DS: 雙流並行通訊重疊排程 (Overlap > 85%)
    DS->>NCCL: 啟動跨節點 P2P / All-Reduce (Comm Stream)
    DS->>GPU: 非同步排程張量注意力核心計算 (Compute Stream)
    GPU-->>NCCL: cudaEventRecord(compute_ready)
    NCCL-->>GPU: cudaStreamWaitEvent(comm_complete)
    end

    NCCL->>BFT: 送交各節點 Intermediate State Hashes
    BFT->>BFT: 執行 FSM 狀態投票 ($n \ge 3f + 1$)
    
    alt 達成共識 (Quorum 達成無分叉)
        BFT->>GPU: 發動 DvP 原子狀態 Commit
        GPU->>ZDR: 產出 Settlement Block 與 State Snapshot
    else 異常漂移或超時 (Heartbeat Timeout / Discrepancy)
        BFT->>BFT: 觸發 1.35x 阻尼衰減 / 拒絕非法節點 Proposal
        BFT->>ZDR: 宣告 Rollback，發送 Slashing 警報
    end

    ZDR->>ZDR: 執行 scratchpad zero_() 與弱引用銷毀
    ZDR-->>C: 返回終態簽名與 Execution Summary (Zero-Brain Split Verified)

```

### 圖三：動態數值與阻尼狀態轉移圖 (stateDiagram-v2)

```mermaid
   stateDiagram-v2
    [*] --> STATE_IDLE: 節點初始化完成

    STATE_IDLE --> STATE_INGRESS: 收到跨節點 Swarm 任務
    STATE_INGRESS --> STATE_DUAL_STREAM: 驗章通過且 VRAMGuard 安全 (< 50GB)
    STATE_INGRESS --> STATE_REJECT: 驗簽失敗 / 顯存預算超標
    
    STATE_DUAL_STREAM --> STATE_OVERLAP_EXEC: 雙流非同步啟動 (Compute || Comm)
    
    state STATE_OVERLAP_EXEC {
        [*] --> Compute_Triton
        --
        [*] --> Comm_NCCL
    }

    STATE_OVERLAP_EXEC --> STATE_BFT_PROPOSE: 階層計算完成 & Event 同步

    state STATE_BFT_PROPOSE {
        [*] --> PrePrepare
        PrePrepare --> Prepare: 廣播節點狀態摘要
        Prepare --> Commit: 收到 >= 2f+1 簽名
        Commit --> [*]
    }

    STATE_BFT_PROPOSE --> STATE_DAMPING: 節點狀態散度漂移 (0.05 < Div <= 0.15)
    STATE_DAMPING --> STATE_OVERLAP_EXEC: 注入 1.35x 步長阻尼並收縮權重

    STATE_BFT_PROPOSE --> STATE_CIRCUIT_BREAKER: 檢測到雙花分叉 / 腦裂超時 (> 200ms)
    STATE_CIRCUIT_BREAKER --> STATE_ZDR_PURGE: 凍結狀態機，執行零殘留清空

    STATE_BFT_PROPOSE --> STATE_DVP_SETTLE: 共識完畢且狀態對齊
    STATE_DVP_SETTLE --> STATE_ZDR_PURGE: 生成 Merkle Proof 並掛載 S3
    
    STATE_ZDR_PURGE --> STATE_IDLE: 顯存釋放、Audit Hash 寫入，重回待命
    STATE_REJECT --> [*]

```

### 圖四：安全邊界、顯存熔斷與異質網路防護隔離圖 (graph LR)

```mermaid
   graph LR
    subgraph Network_Boundary ["異質節點通訊邊界 (Network Fortress)"]
        NodeTraffic[Inbound Node Traffic] -->|gRPC / NCCL TLS| DDOSFilter[動態流量清洗 & 防重放攻擊]
        DDOSFilter -->|驗簽通過| TokenGate[Byzantine Node Registry]
    end

    subgraph Memory_Safety_Ring ["顯存安全熔斷 (VRAMGuard 50GB Limit)"]
        TokenGate --> VRAMMonitor{即時分配顯存}
        VRAMMonitor -->|< 40GB| NormalZone[綠色安全區: 全通量雙流]
        VRAMMonitor -->|40GB - 48GB| WarningZone[黃色警告區: 降載 Batch, 限制 Prefetch]
        VRAMMonitor -->|> 50GB| HardTrip[紅色熔斷: OOM-Kill 逃生, 立即 ZDR 銷毀]
    end

    subgraph BFT_State_Isolation ["狀態一致性防禦 (Zero-Split-Brain Sandbox)"]
        NormalZone --> StateCheck{狀態雜湊偏差 e}
        WarningZone --> StateCheck
        StateCheck -->|e <= 0.01| FastPath[快路結算 Commit]
        StateCheck -->|0.01 < e <= 0.05| DampingPath[自適應 1.35x 阻尼平滑修正]
        StateCheck -->|e > 0.05| IsolationBay[拜占庭節點踢除 & Slashing 懲罰]
    end

```

### 📊 表一：系統資源調配、臨界邊界與防禦矩陣表

| 管線階段 (Phase) | 核心監控指標 | 正常工作規格 (Green Zone) | 臨界警告門檻 (Yellow Alert) | 硬熔斷/防禦動作 (Red Tripped) | Fallback 逃生路徑與 ZDR 處置 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress** | 封包合法性、Signature 驗證延遲 | 延遲 < 2.0 ms，格式通過率 100% | 單節點重試次數 >= 3 次 | 立即阻斷該 IP/節點連線，記號拉黑 | 拒絕請求，不分配 GPU Tensor 顯存 |
| **Phase 2: Staging** | 雙流通訊遮蔽率 (Ratio)、VRAM 佔用 | Overlap Ratio >= 85%，顯存 < 40 GB | 75% <= Ratio < 85% 或 顯存 >= 45 GB | 暫停非關鍵 prefetch，將 NCCL 通訊分組降階 | 強制執行顯存垃圾回收，回退至單流串行保全機制 |
| **Phase 3: Compute** | Triton 核心延遲、數值極值、FSM 票數 | 運算時間 < 15 ms，無 NaN/Inf，Quorum >= 2f+1 | 梯度散度 Delta >= 0.05，節點延遲抖動 > 50 ms | 觸發動態 1.35x 阻尼係數，收縮更新步長 | 隔離未簽名節點；若 Quorum 不足則拒絕狀態遷移 |
| **Phase 4: Settle & ZDR** | DvP 結算原子性、中介張量殘留、審計 Commit | 結算 100% 成功，Scratchpad 記憶體 0 殘留 | 跨節點二階段提交 ACK 延遲 > 150 ms | 終止 DvP 交易，全域調度回滾 (Atomic Rollback) | 啟動 zero_() 暴力實體擦除，將失敗 Trace 寫入 S3 |