
## PHANToM GRID TECHNICAL SPECIFICATION WHITE PAPER
MODULE ID       : PG-MOD-11-DIST
MODULE NAME     : distributed-cluster-synchronizer (多節點分散式時鐘同步與狀態機複製)
ARCH LEVEL      : 04_功能模組庫_Level2_Modules/distributed_synchronizer/
TARGET SPEC     : 01_頂層總綱與架構_Specs/SPEC_11_Distributed_Cluster_Synchronizer.md
UPSTREAM DEPS   : PG-MOD-08 (ppm-redundancy-vault)
                  PG-MOD-10 (system-orchestrator)
SYNC PROTOCOL   : IEEE 1588 PTP 亞微秒時鐘硬體同步 / 輕量 Raft 狀態機共識
SAFETY/GOV      : ASIL-D 腦裂分區隔離 / 瞬態抖動平滑濾波 / ZDR 節點下線物理擦除
---

## 圖一：系統總體拓撲圖 (System Topology)


```mermaid
graph TD
    subgraph Master_Node["主控叢集節點 Leader Node"]
        Leader_Orch["PG-MOD-10: 系統調度器"]
        Leader_PTP["PTP Master 時鐘源<br/>Hardware Timestamping"]
        Leader_Raft["Raft 狀態機共識引擎<br/>Log Replication Leader"]
    end

    subgraph Follower_Nodes["從屬計算節點群 Follower Worker Nodes"]
        F1["從節點 A: PG-MOD-01 幾何計算"]
        F2["從節點 B: PG-MOD-04 物理解算"]
        F3["從節點 C: PG-MOD-09 邊緣渲染"]
    end

    subgraph Cluster_Governance["分區容錯與熔斷閘門 Split-Brain & Circuit Breaker"]
        Heartbeat_Monitor["叢集心跳與網絡延遲監控<br/>Round-Trip RTT Watchdog"]
        Quorum_Guard["法定人數校驗閘門<br/>Quorum Guard"]
        ZDR_Isolate_Gate["ASIL-D 孤島節點 ZDR 銷毀中樞<br/>Node Eviction & Scrub"]
    end

    Leader_PTP -->|"Sync / Follow_Up UDP 319-320"| F1
    Leader_PTP -->|"Sync / Follow_Up UDP 319-320"| F2
    Leader_PTP -->|"Sync / Follow_Up UDP 319-320"| F3

    Leader_Raft <-->|"AppendEntries RPC"| F1
    Leader_Raft <-->|"AppendEntries RPC"| F2
    Leader_Raft <-->|"AppendEntries RPC"| F3

    Leader_Orch <--> Leader_Raft
    Leader_Raft --> Heartbeat_Monitor
    Heartbeat_Monitor --> Quorum_Guard
    Quorum_Guard -.->|"網絡分區失聯超時"| ZDR_Isolate_Gate
```

## 圖二：全生命週期時序圖 (End-to-End Lifecycle Sequence)

```mermaid
sequenceDiagram
    autonumber
    participant Master as Leader 節點 (MOD-11)
    participant Slave as Follower 節點
    participant PTP as 硬體時鐘引擎
    participant StateMachine as 分散式狀態機
    participant ZDR as ZDR 節點熔斷閘門

    Note over Master,Slave: [時鐘微秒級校準週期 (PTP Phase)]
    Master->>Slave: 發送 Sync 報文 (記錄 $t_1$)
    Slave->>Slave: 接收 Sync 報文 (記錄 $t_2$)
    Master->>Slave: 發送 Follow_Up 報文 (附帶 $t_1$ 精確時間戳)
    Slave->>Master: 回送 Delay_Req 報文 (記錄 $t_3$)
    Master->>Slave: 回送 Delay_Resp 報文 (記錄 $t_4$)
    Slave->>Slave: 解算 Offset = [(t2 - t1) - (t4 - t3)] / 2
    Slave->>PTP: 修正本地硬體晶振偏差

    Note over Master,Slave: [狀態機事務廣播週期 (Raft Phase)]
    Master->>Slave: AppendEntries RPC (提案時空快照 Hash)
    Slave->>StateMachine: 寫入本機預寫日誌 (WAL)
    Slave-->>Master: 回覆 Success ACK
    Master->>Master: 達成多數派 (Quorum Acked)
    Master->>Slave: 發佈 Commit 指令

    alt 偵測到網絡分區中斷 (Heartbeat Timeout > 150ms)
        Slave->>Slave: 判定失聯與法定人數崩潰
        Slave->>ZDR: 進入 ASIL-D 安全孤島模式
        ZDR->>Slave: 擦除未提交共識快照 (0xAA -> 0x00)
        Slave-->>Master: 節點離線標記
    end
```

## 圖三：動態數值與阻尼狀態圖 (State Dynamics & Damping Control)

```mermaid
stateDiagram-v2
    [*] --> StandbyInit: 初始化網絡套接字與 PTP 網卡時間戳
    
    StandbyInit --> SynchronizedNominal: 叢集時鐘偏差 < 100ns 且握手成功

    state SynchronizedNominal {
        [*] --> ClockTracking
        ClockTracking --> ConsensusReplication: 時鐘偏移量合格 (< 500ns)
        ConsensusReplication --> CommitSnapshot: 法定人數確認 (> 50%)
        CommitSnapshot --> [*]
    }

    SynchronizedNominal --> PhaseJitterDamping: 晶振漂移突增 (500ns ~ 2.0us)

    state PhaseJitterDamping {
        [*] --> ApplyKalmanFilter
        ApplyKalmanFilter --> ClampClockDriftRate: 啟用 1.25x 阻尼平滑補償
        ClampClockDriftRate --> [*]
    }

    PhaseJitterDamping --> SynchronizedNominal: 時鐘偏差收斂 (< 500ns)
    
    SynchronizedNominal --> SplitBrainIsolation: 網絡分區/少數派失聯
    PhaseJitterDamping --> SplitBrainIsolation: 連續 3 次 Heartbeat 遺失

    state SplitBrainIsolation {
        [*] --> FreezeWriteOperations
        FreezeWriteOperations --> DowngradeToReadOnly: 鎖定為唯讀狀態
        DowngradeToReadOnly --> ScrubUncommittedData: 執行 0xAA/0x00 物理覆寫
    }

    SplitBrainIsolation --> [*]: 節點安全隔離

```

## 圖四：安全邊界與顯存熔斷圖 (Security Boundary & Memory Circuit Breaker)

```mermaid
graph LR
    subgraph Network_Ingress_Domain["分散式網絡通訊域 (Cluster Network Ring)"]
        PTP_Socket["PTP 專用通道 [UDP 319/320]"]
        Raft_RPC["狀態機複製通道 [TCP/IPC Ring]"]
    end

    subgraph Drift_Watchdog_Boundary["時鐘偏差硬邊界 (ASIL-D Drift Guard)"]
        Green_Drift["綠區: 標稱同步精度<br/>Offset < 500 ns"]
        Yellow_Drift["黃區: 阻尼平滑補償<br/>500 ns <= Offset <= 2000 ns"]
        Red_Drift["紅區: 失步與腦裂判定<br/>Offset > 5000 ns / Timeout > 150 ms"]
    end

    subgraph Isolation_Defense["分區隔離與節點銷毀動作 (Hardware Protection)"]
        Drop_Consensus["中斷未提交事務日誌"]
        Mem_Zero["共享時鐘緩衝區 0xAA 清零"]
        Isolate_Node["切斷調度派發通道"]
    end

    PTP_Socket --> Green_Drift
    Raft_RPC --> Green_Drift

    Green_Drift -->|網絡延遲波動| Yellow_Drift
    Yellow_Drift -->|失步未收斂| Red_Drift

    Red_Drift -->|ASIL-D 觸發隔離| Isolation_Defense
    Isolation_Defense --> Drop_Consensus
    Isolation_Defense --> Mem_Zero
    Isolation_Defense --> Isolate_Node

```

---
### 表一：系統資源調配、臨界邊界與防禦矩陣表

| 階段別 (Phase) | 核心監測指標 | 標稱安全區間 (Nominal) | 臨界溢出閾值 (Critical Limit) | 觸發防禦機制與熔斷動作 (Defense Policy) | 降級模式狀態 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress**<br/>時鐘採集與戳記 | **PTP 時鐘偏差**<br/>(`ptp_clock_offset_ns`) | $\le 500\text{ ns}$ | **$> 2000\text{ ns}$**<br/>(硬體時鐘失步) | 啟動卡爾曼濾波時鐘相位補償，注入 $1.25\times$ 晶振阻尼，暫停高精度多卡渲染。 | 降級為軟體時鐘平滑 |
| **Phase 1: Ingress**<br/>網絡通訊延遲 | **節點往返 RTT**<br/>(`network_rtt_ms`) | $\le 1.0\text{ ms}$ | **$> 5.0\text{ ms}$**<br/>(網絡鏈路壅塞) | 壓縮心跳封包，丟棄非關鍵追蹤日誌，僅保留 Raft 投票與時鐘同步心跳。 | 啟用通訊背壓節流 |
| **Phase 2: Staging**<br/>共識日誌入隊 | **未確認日誌隊列長度**<br/>(`uncommitted_log_len`) | $\le 32\text{ entries}$ | **$> 128\text{ entries}$**<br/>(從節點堆積) | 暫停 Master 提案寫入，強制觸發快照壓縮 (Snapshot Compaction)，釋放隊列內存。 | 凍結寫入並強制快照 |
| **Phase 2: Staging**<br/>同步共享內存 | **分散式共享記憶體**<br/>(`dist_shm_allocated_mb`) | $\le 64\text{ MB}$ | **$> 128\text{ MB}$**<br/>(分散式顯存溢出) | 阻斷新增跨節點張量廣播，切換至本機快取模式，強制執行垃圾回收。 | 停用分散式張量鏡像 |
| **Phase 3: Compute**<br/>狀態機共識決策 | **法定人數確認率**<br/>(`quorum_ack_ratio`) | $\ge 66.7\%$ (多數派) | **$\le 50.0\%$**<br/>(網絡分區/少數派) | 判定分區腦裂 (Split-Brain)，拒絕任何狀態變更，即刻切換為安全唯讀隔離模式。 | 節點進入唯讀孤島 |
| **Phase 4: Governance**<br/>分區熔斷與 ZDR | **節點心跳失聯超時**<br/>(`cluster_heartbeat_timeout_ms`)| $\le 50.0\text{ ms}$ | **$> 150.0\text{ ms}$**<br/>(硬節點掉線) | 物理剔除失聯節點，對未落盤事務緩衝區執行 0xAA $\to$ 0x00 覆寫銷毀，保存 Merkle 隔離紀錄。 | 節點物理切離熔斷 |
