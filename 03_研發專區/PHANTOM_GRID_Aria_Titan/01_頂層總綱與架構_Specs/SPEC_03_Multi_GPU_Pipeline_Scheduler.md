# PHANToM Grid 技術白皮書：multi-gpu-pipeline-scheduler
**模組代號**：PG-MOD-03-MPS
**架構階層**：04_功能模組庫_Level2_Modules/multi_gpu_scheduler/
**上游依賴**：neural-appearance-renderer, phantom-4d-spatiotemporal-anchor
**下游介面**：主管線 DiT 分布式去噪循環, 動態 Critic 仲裁器
**規範版本**：v2.4.0-phantom

---

### 圖一：系統總體架構與拓撲圖 (`graph TD`)

```mermaid
graph TD
    Client["DiT Global Engine (Default Stream / Multi-GPU)"] --> Ingress["Phase 1: Ingress Gateway & World Topology Guard"]
    WorldState["NCCL Ring Comm (World Size: N GPUs)"] --> Ingress
    
    subgraph VRAMGuard["Global VRAMGuard Hard Ceiling (50.0 GiB / GPU)"]
        Ingress -->|"Peak VRAM < 45GB Normal"| Staging["Phase 2: Static Distributed Buffer Pool"]
        Ingress -->|"> 50GB Alert on ANY Node"| GlobalTrip["Collective Hard Backoff & Eviction"]
    end

    subgraph DualStreamEngine["Dual-Stream Overlap Engine (GPU Local)"]
        Staging --> StreamDefault["Stream 0: Compute DiT Denoise Step"]
        Staging --> StreamAsync["Stream 1: Async Epipolar & Comm Reduce"]
        StreamDefault -.->|"cudaEventRecord(CompDone)"| SyncBar["Non-Blocking Event Barrier"]
        StreamAsync -.->|"cudaStreamWaitEvent"| SyncBar
        SyncBar --> OverlapCalc["Compute/Comm Overlap Evaluation (>=85%)"]
    end

    Phase3["Phase 3: NCCL Ring AllReduce & Drift Consensus FSM"]
    OverlapCalc --> Phase3
    
    subgraph GovernanceChain["Phase 4: Governance & ZDR Memory Barrier"]
        Phase3 --> OutSynced["Globally Reconciled Latents (B, T, C, H, W)"]
        Phase3 --> ZDR["ZDR: Cross-GPU Buffer In-place .zero_()"]
        ZDR --> Audit["SHA-256 Distributed Consensus Proof"]
    end
```
### 圖二：全生命週期時序互動流向圖 (sequenceDiagram) 
```mermaid
    sequenceDiagram
    autonumber
    actor DiT as DiT Pipeline Rank 0..N
    participant GW as Ingress Gateway & Comm Init
    participant Guard as Global VRAMGuard
    participant Staging as Zero-Alloc Static Pool
    participant S0 as Stream 0 (Denoise Compute)
    participant S1 as Stream 1 (NCCL AllReduce)
    participant FSM as Consensus State Machine
    participant ZDR as ZDR Engine & Audit Logger

    DiT->>GW: 提交當前步驟平滑張量與跨卡節點排程
    GW->>Guard: 審查集群顯存水位 (<50GB) & NCCL 健康心跳
    Guard-->>GW: 顯存健康 (HEALTHY)
    GW->>Staging: 鎖定靜態對稱緩衝區 (Static Ring Pool)
    
    par 雙流並行運算與通訊遮蔽
        GW->>S0: 派發本地特徵神經網絡計算 (Compute Workload)
        GW->>S1: 派發非同步 NCCL AllReduce 梯次遷移媒介
    end
    
    S0->>S0: 記錄計算完成事件 Event_Comp
    S1->>S1: 記錄通訊完成事件 Event_Comm
    S0->>S1: 跨流非阻塞握手 (StreamWaitEvent)
    
    S1->>FSM: 提交全局聚合誤差 e_consensus
    alt e_consensus <= 0.08
        FSM->>FSM: 大約步進8幀數，重組遮蔽率達標 (88.0%)
    else e_consensus > 0.08 或者是階梯式波動
        FSM->>FSM: 衰減 1.35x 剛性集群阻尼收斂
    end
    
    FSM->>DiT: 交付跨卡對齊張量
    FSM->>ZDR: 穿透分部分式中介張量物理銷毀
    ZDR->>ZDR: 各卡原地 .zero_()，斷言弱ref is None
    ZDR->>Audit: 計算全域張量首階 SHA-256 指標
    Audit-->>DiT: 簽發分佈式結算審計收執

```
### 圖三：動態數值與阻尼狀態轉移圖 (stateDiagram-v2)
```mermaid
stateDiagram-v2
    [*] --> CLUSTER_STANDBY: 集群初始化 / NCCL 通訊環鎖定
    CLUSTER_STANDBY --> INGRESS_VERIFY: 接收步驟排程張量
    
    INGRESS_VERIFY --> DUAL_STREAM_EXEC: 顯存 < 50GB 且 NCCL 同步握手成功
    INGRESS_VERIFY --> COLLECTIVE_MELTDOWN: 任一節點超標或 NCCL 死鎖逾時 (強制中斷)
    
    state DUAL_STREAM_EXEC {
        [*] --> ComputeCommParallel
        ComputeCommParallel --> OverlapCheck: 回鎖通訊遮蔽率
    }

    DUAL_STREAM_EXEC --> CONSENSUS_NOMINAL: 全局殘差 e <= 0.08 且 遮蔽率 >= 85%
    DUAL_STREAM_EXEC --> COLLECTIVE_DAMPING: 0.08 < e <= 0.15 或 階梯波動
    
    state COLLECTIVE_DAMPING {
        [*] --> BroadcastDamp: 跨卡聚合 1.35x 剛性梯度阻尼
    }

    COLLECTIVE_DAMPING --> DRIFT_ESCALATION: 連續 3 步殘差
    
    state DRIFT_ESCALATION {
        [*] --> ClusterFreeze: 凍結步進更新，啟動隔離安全點
    }

    CONSENSUS_NOMINAL --> GOVERNANCE_ZDR: 雙流通訊順利達成
    COLLECTIVE_DAMPING --> GOVERNANCE_ZDR: 阻尼通訊收斂達成
    DRIFT_ESCALATION --> GOVERNANCE_ZDR: 熔斷隔離完成
    
    state GOVERNANCE_ZDR {
        [*] --> MultiGpuZero: 所有 Rank 原地 .zero_() 抹除
        MultiGpuZero --> DistributedProof: 簽發跨卡 SHA-256 狀態收執
    }

    GOVERNANCE_ZDR --> CLUSTER_STANDBY: 邁進事件鏈，歸還靜態池

```
### 圖四：多卡集體顯存守護、安全邊界與防禦隔離圖 (graph LR)
```mermaid
graph LR
    subgraph VRAMGuard_Collective["多卡集體顯存守護 (VRAMGuard)"]
        VG1["單卡軟告警: 45.0 GiB (90%)<br/>觸發靜態緩衝池緊急清理"]
        VG2["全域硬熔斷: 50.0 GiB (100%)<br/>任一節點超標即全集群安全拒絕"]
    end

    subgraph Comm_Safety_Contract["分佈式通訊安全合約"]
        C1["通訊遮蔽率底線: Overlap Ratio >= 85%"]
        C2["死鎖防護超時: Event Sync <= 10.0ms"]
        C3["Rank 數值一致性: max(|Rank_i - Rank_j|) <= 1e-4"]
    end

    subgraph Isolation_Action["防護處置動作"]
        IA1["1.35x 全域剛性阻尼同步"]
        IA2["Cluster Freeze 凍結歷史緩衝區"]
        IA3["跨節點 ZDR 原地清零與弱引用銷毀"]
    end

    VRAMGuard_Collective --> Isolation_Action
    Comm_Safety_Contract --> Isolation_Action

```
### 表一：系統資源調配、臨界邊界與防禦矩陣表

| 階段別 (Phase) | 監控指標 / 變數合約 | 正常規格 (Nominal) | 臨界超標門檻 (Critical) | 自動防禦處置動作 (Action) | Fallback 逃生路徑 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress** | 多卡顯存水位 (`max_vram_peak_all_ranks`) | <= 45.0 GiB | > 50.0 GiB（任一節點） | 觸發集群級拒絕，回退當前步更新 | 丟棄批次並使用上一安全幀快照補間 |
| **Phase 1: Ingress** | NCCL 連通性與心跳 | Ping 心跳正常 | 逾時 > 100 ms 或連線中斷 | 判定集群腦裂，強制中斷任務並隔離 | 降級為本機單卡隔離運算模式 |
| **Phase 2: Staging** | 靜態緩衝池生命週期 | 預分配固定顯存 (zero-alloc) | 偵測到動態 cudaMalloc | 攔截違規請求，強制使用預先鎖定緩衝區 | 靜態對稱環形緩衝區循環複寫 |
| **Phase 3: Compute** | 計算/通訊重疊遮蔽率 | >= 85%（基準實測 88.0%） | < 75% 連續兩步 | 自動調整 Non-Default Stream 顆粒度 | 縮小微批次 (Micro-batch) 提高並行度 |
| **Phase 3: Compute** | 跨卡聚合對極殘差 e_consensus | e <= 0.08 | 0.08 < e <= 0.15 | 集體啟動 **1.35x 剛性阻尼衰減** | 全域特徵平滑縮放 |
| **Phase 4: Governance** | 跨卡中介張量銷毀 (ZDR) | 各節點弱引用銷毀 (ref is None) | 任何節點記憶體殘留 (ref is not None) | 全節點執行 .zero_() 就地置零、del、gc.collect() | 觸發硬性 Assert 終止集群防止洩漏 |
| **Phase 4: Governance** | 分佈式狀態審計 | 多卡 SHA-256 指紋共識一致 | 指紋不一致（資料撕裂） | 標記腦裂警報，阻斷特徵交付 | 丟棄異常特徵並回溯至上一一致性存證點 |