SPEC_07_Distributed_Swarm.md# PHANToM Grid 技術白皮書：swarm-consensus-engine
**模組代號** : PG-MOD-07-SWARM
**架構階層** : 04_功能模組庫_Level2_Modules/swarm_consensus/ / 01_頂層總綱與架構_Specs
**上游依賴** : dynamic-physics-critic (PG-MOD-04), edge_perception (PG-MOD-06), multi_gpu_scheduler (PG-MOD-03)
**下游介面** : 05_中樞大腦與路由 (titan_orchestrator.py), 全域 Solana DvP 結算合約, 跨主機 NCCL 通訊環
**規範版本** : v2.4.0-phantom

---

### 圖一：系統總體架構與拓撲圖 (graph TD)

```mermaid
graph TD
    subgraph SwarmNodes["[分散式異質叢集節點群 Rank 0..N]"]
        Node0["叢集主導節點 (Leader Rank 0)<br/>NCCL Root / Solana RPC 接口"]
        Node1["協同節點 A (Follower Rank 1)<br/>Edge Worker / Non-Default Stream"]
        NodeN["協同節點 N (Follower Rank N)<br/>異質算力節點 / Pinned Pool"]
    end
    subgraph Phase1["[Phase 1: Ingress & Distributed Handshake]"]
        P1_NetCheck{"NCCL 心跳哨兵 & 網絡延遲檢驗 (Ping <= 10ms)"}
        P1_RingRing["靜態無鎖通訊環 (Static NCCL Communicator)"]
        P1_Topology["異質節點拓撲對齊 (P2P / NVLink / RDMA Direct)"]
    end
    subgraph Phase2["[Phase 2: Staging & Global VRAMGuard]"]
        VRAM_Collective{"全域集體顯存守護 (單卡警戒 45GB / 全域硬紅線 50GB)"}
        P2_ZeroAlloc["零動態分配靜態緩衝池 (Zero-Alloc Static Comm Pool)"]
        P2_Tripwire["集體熔斷阻斷器 (Collective Tripwire: 阻斷腦裂)"]
    end
    subgraph Phase3["[Phase 3: Compute - 雙流重疊排程與共識聚合]"]
        Stream_Compute["Stream 0: 本地去噪與幾何計算"]
        Stream_Comm["Stream 1: NCCL AllReduce 異步梯度傳輸"]
        Event_Sync{"CUDA 非阻塞事件握手 (cudaStreamWaitEvent)"}
        Overlap_Meter["通訊遮蔽率計量器 (Target > 85%)"]
        FSM_Arbiter{"共識 FSM 仲裁器 (跨卡殘差 e_consensus)"}
        Stream_Compute --> Event_Sync
        Stream_Comm --> Event_Sync
        Event_Sync --> Overlap_Meter
        Overlap_Meter --> FSM_Arbiter
    end
    subgraph Phase4["[Phase 4: Governance, DvP 結算與分散式 ZDR]"]
        DvP_Settler["全域 DvP / FSM 原子結算器 (Solana 狀態機原子落地)"]
        Dist_ZDR["跨節點 ZDR 原地清零銷毀器 (Multi-Rank zero_() 驗收)"]
        Dist_Audit["跨主機 SHA-256 狀態一致性審計 (Anti-Fork Proof / 合規存證)"]
    end
    Node0 --> P1_NetCheck
    Node1 --> P1_NetCheck
    NodeN --> P1_NetCheck
    P1_NetCheck -->|正常連通| P1_RingRing
    P1_RingRing --> P1_Topology
    P1_Topology --> VRAM_Collective
    VRAM_Collective -->|< 50.0 GB| P2_ZeroAlloc
    VRAM_Collective -->|>= 50.0 GB| P2_Tripwire
    P2_Tripwire -->|觸發集群熔斷| Dist_ZDR
    P2_ZeroAlloc --> Stream_Compute
    P2_ZeroAlloc --> Stream_Comm
    FSM_Arbiter -->|e <= 0.08| DvP_Settler
    FSM_Arbiter -->|0.08 < e <= 0.15| Dist_ZDR
    DvP_Settler --> Dist_ZDR
    Dist_ZDR --> Dist_Audit
```

---

### 圖二：全生命週期時序互動流向圖 (sequenceDiagram)

```mermaid
sequenceDiagram
    autonumber
    actor DiT as DiT 排程主中樞 (Leader Rank 0)
    participant GW as 叢集入口閘門 (Phase 1 Ingress)
    participant Guard as 全域顯存哨兵 (Global VRAMGuard)
    participant Staging as 靜態對稱記憶池 (Phase 2 Staging)
    participant S0 as Stream 0 (本地計算流)
    participant S1 as Stream 1 (NCCL 通訊流)
    participant FSM as 拜占庭共識仲裁 (Phase 3 FSM)
    participant ZDR as 跨節點銷毀與結算 (Phase 4 Governance)
    DiT->>GW: 提交多卡跨步排程與異質拓撲配置
    GW->>Guard: 輪詢全叢集節點顯存水位 (警戒 45GB / 熔斷 50GB)
    alt 任一節點顯存 >= 50.0 GB 或網路心跳逾時
        Guard-->>GW: 拋出集群飽和異常 (VRAM Meltdown)
        GW->>ZDR: 強制執行集體清理退避
        ZDR-->>DiT: 503 叢集降級為單卡隔離模式
    else 顯存受控且連線綠燈
        Guard->>Staging: 鎖定對稱通訊緩衝區 (Zero-Alloc Static Pool)
        Staging->>S0: 派發本地神經特徵計算 (Local Compute)
        Staging->>S1: 派發異步 NCCL AllReduce 幾何漂移指標
        Note over S0,S1: 雙流非同步並行執行，實現通訊延遲隱藏 (>85%)
        S0->>S0: 標記計算完成事件 Event_Comp
        S1->>S1: 標記傳輸完成事件 Event_Comm
        S0->>S1: 跨流非阻塞事件同步 (StreamWaitEvent)
        S1->>FSM: 提交全局聚合對極誤差 e_consensus
        alt 誤差正常收斂 (e <= 0.08)
            FSM->>FSM: 認定共識達成，維持 1.0x 標準增益
        else 跨節點抖動 (0.08 < e <= 0.15)
            FSM->>FSM: 全叢集廣播 1.35x 剛性幾何阻尼衰減
        else 節點嚴重離群 (e > 0.15 或拜占庭分叉)
            FSM->>FSM: 觸發 Cluster Freeze，阻斷異常節點權重更新
        end
        FSM->>ZDR: 交付跨卡對齊張量與 DvP 結算憑據
        ZDR->>ZDR: 所有 Rank 原地 zero_() 抹除中介張量
        ZDR->>ZDR: 驗證弱引用歸零 (assert ref is None)
        ZDR->>ZDR: 計算跨節點 SHA-256 狀態一致性指紋
        ZDR-->>DiT: 200 OK 簽發 DvP 跨鏈結算與審計放行收執
    end
```

---

### 圖三：動態數值與阻尼狀態轉移圖 (stateDiagram-v2)

```mermaid
stateDiagram-v2
    [*] --> CLUSTER_STANDBY : 叢集開機 / NCCL 通訊環初始化
    CLUSTER_STANDBY --> INGRESS_VERIFY : 接收多卡步進排程
    INGRESS_VERIFY --> DUAL_STREAM_EXEC : 節點顯存 < 50GB 且通訊握手健康
    INGRESS_VERIFY --> COLLECTIVE_MELTDOWN : 任一節點超標 (>=50GB) 或網路死鎖
    state DUAL_STREAM_EXEC {
        [*] --> OverlapParallel : 啟動雙流重疊
        OverlapParallel --> OverlapCheck : 測量通訊遮蔽率
    }
    DUAL_STREAM_EXEC --> CONSENSUS_NOMINAL : 殘差 e <= 0.08 且 遮蔽率 >= 85%
    DUAL_STREAM_EXEC --> COLLECTIVE_DAMPING : 0.08 < e <= 0.15 或 節點延遲抖動
    state COLLECTIVE_DAMPING {
        [*] --> BroadcastDamp : 廣播 1.35x 剛性集群阻尼收縮
    }
    COLLECTIVE_DAMPING --> DRIFT_ESCALATION : 連續 3 步共識發散
    state DRIFT_ESCALATION {
        [*] --> ClusterFreeze : 凍結全域權重更新，啟動隔離安全快照
    }
    CONSENSUS_NOMINAL --> GOVERNANCE_ZDR : 共識聚合成功
    COLLECTIVE_DAMPING --> GOVERNANCE_ZDR : 阻尼調整完成
    DRIFT_ESCALATION --> GOVERNANCE_ZDR : 凍結降級完畢
    COLLECTIVE_MELTDOWN --> GOVERNANCE_ZDR : 熔斷清零處置
    state GOVERNANCE_ZDR {
        [*] --> MultiGpuZero : 各卡原地 zero_() 實體銷毀
        MultiGpuZero --> AntiForkVerify : 檢查弱引用與抗分叉指紋
        AntiForkVerify --> SettlementSeal : 簽發全域 DvP / SHA-256 收執
    }
    GOVERNANCE_ZDR --> CLUSTER_STANDBY : 歸還對稱緩衝池，重置狀態機
```

---

### 圖四：多卡集體顯存守護、安全邊界與防禦隔離圖 (graph LR)

```mermaid
graph LR
    subgraph VRAMGuard_Collective["[多卡集體顯存守護 (Collective VRAMGuard)]"]
        VG1["單卡軟預警: 45.0 GiB (90%)<br/>觸發靜態緩衝池非同步回收"]
        VG2["全域硬熔斷: 50.0 GiB (100%)<br/>任一節點超標即全集群安全拒絕"]
    end
    subgraph Comm_Safety_Contract["[分散式通訊安全與共識邊界]"]
        C1["通訊遮蔽率底線: Overlap Ratio >= 85%"]
        C2["死鎖防護超時: Event Sync <= 10.0ms"]
        C3["Rank 數值一致性: max(|Rank_i - Rank_j|) <= 1e-4"]
    end
    subgraph Isolation_Action["[防護隔離與處置動作]"]
        IA1["1.35x 全域剛性阻尼衰減同步"]
        IA2["Cluster Freeze 凍結歷史緩衝區"]
        IA3["跨節點 ZDR 原地清零與弱引用銷毀"]
    end
    VG1 --> IA1
    VG2 --> IA3
    C1 --> IA1
    C2 --> IA2
    C3 --> IA3
```

---

### 表一：系統資源調配、臨界邊界與防禦矩陣表

| 階段別 (Phase) | 核心監控指標 (Metric) | 正常規格 (Nominal) | 臨界超標門檻 (Critical) | 自動防禦處置動作 (Action) | Fallback 逃生路徑 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress** | 多卡顯存水位 (max_vram_peak) | <= 45.0 GiB | **> 50.0 GiB (硬熔斷)** | 觸發集群級硬熔斷，拒絕批次並阻斷注入 | 丟棄當前批次，復用前一安全幀快照 |
| **Phase 1: Ingress** | NCCL 連通心跳 (ping_dt) | Ping 正常 (<= 5 ms) | 逾時 > 100 ms 或連線中斷 | 判定集群腦裂，強制中斷任務並隔離節點 | 自動降級為本機單卡隔離運算模式 |
| **Phase 2: Staging** | 緩衝池配置模式 (lloc_mode) | 預分配固定顯存 (zero-alloc) | 偵測到動態 cudaMalloc 申請 | 攔截違規請求，強制使用預先鎖定靜態池 | 循環重寫覆蓋靜態對稱環形緩衝區 |
| **Phase 3: Compute** | 重疊遮蔽率 (overlap_ratio) | >= 85% (基準實測 88.0%) | < 75% 連續兩步進 | 動態調整 Non-Default Stream 排程顆粒度 | 縮小微批次提高並行重疊度 |
| **Phase 3: Compute** | 跨卡對極殘差 (e_consensus) | e <= 0.08 | ** .08 < e <= 0.15** | 全叢集集體施加 **1.35x 剛性阻尼衰減** | 連續 3 步超標則啟動 Cluster Freeze |
| **Phase 4: Governance** | 跨卡張量銷毀 (
ef_count) | ssert weakref is None | 任何節點殘留 (
ef is not None) | 全節點執行 .zero_() 就地置零、gc.collect() | 觸發硬性 Assert 終止管線防止洩漏 |
| **Phase 4: Governance** | 分散式狀態一致性 (udit_hash) | 多卡 SHA-256 100% 共識 | 指紋不一致 (抗分叉防衛觸發) | 標記腦裂警報，阻斷 DvP 跨鏈結算交付 | 丟棄異常特徵並回溯至上一存證錨點 |
