# PHANToM Grid 技術白皮書：異質叢集共識引擎與 DvP 原子排程 (PG-MOD-07-SWARM)

**模組代號**：PG-MOD-07-SWARM
**架構階層**：04_功能模組庫_Level2_Modules/cluster_consensus_dvp/
**上游依賴**：4d-spatiotemporal-anchor (SPEC_01), dual_stream_ptp_aligner (SPEC_17), nexus_master_brain (SPEC_13)
**下游介面**：embodied-mcp-connector (SPEC_05), vehicle_orchestrator (SPEC_14)
**規範版本**：v2.6.0-phantom-titan
**安全等級**：ISO 26262 ASIL-D 車載異質叢集零腦裂 / Solana 級 DvP 原子交換 / ZDR 0.00MB
**法定落款**：[ RATIFIED & CO-SIGNED BY: 🎖️ COMMANDER JACK HU ✕ 👩‍💼 EXECUTIVE SECRETARY XIAOMI ]

---

### 📁 模組實體檔案結構樹狀圖 (方案 A: 架構抽屜宣告)

```text
PHANTOM_GRID_Aria_Titan\
├── 01_頂層總綱與架構_Specs\
│   └── SPEC_07_Cluster_Consensus_DvP.md         # [本檔案] 異質叢集共識與 DvP 原子排程白皮書
├── 02_基底元素庫_Level0_Elements\
│   └── dvp_state_lock_primitive.py              # Level 0: DvP (Delivery vs Payment) 雙向原子互鎖原語
├── 03_原子小配件_Level1_Parts\
│   └── byzantine_fault_detector.py              # Level 1: 拜占庭容錯抗漂移探針與權重投票器
├── 04_功能模組庫_Level2_Modules\
│   └── cluster_consensus_dvp\
│       ├── __init__.py                          # 模組對外介面宣告
│       ├── consensus_spec.py                    # Level 2 軌道 B: 叢集共識協定規格、資料契約與常數
│       ├── consensus_runner.py                  # Level 2 軌道 A: 四階段狀態機與 1.35x 剛性阻尼調度
│       └── test_closure.py                      # Level 2: 三大工程閉環單元測試
└── 07_混沌門禁驗收_Level5_Tests\
    └── test_consensus_e2e_isolation.py         # Level 5: 雙場景 1,500 次混沌壓測與跨節點 ZDR 銷毀

```

### 圖一：系統總體架構與拓撲圖 (graph TD)

```mermaid
   graph TD
    NodeA["🚗 具身節點 A (Leader: VRAM < 45GB)"] <-->|"gPTP 納秒時鐘流 (SPEC_17)"| NodeB["🚙 具身節點 B (Follower)"]
    NodeA <-->|"gPTP 納秒時鐘流 (SPEC_17)"| NodeC["🚜 具身節點 C (Follower)"]

    subgraph ConsensusCore["PG-MOD-07 異質叢集共識核心"]
        IngressCheck["⚡ Phase 1: 投票封包入口閘門 (時鐘偏差 <= 2.0ms / CRC64 通過)"]
        DvpEngine["🔒 Phase 2: DvP 原子互鎖快取 (dvp_state_lock_primitive.py)"]
        FsmCompute["⚙️ Phase 3: 叢集殘差共識狀態機 (consensus_runner.py)"]
    end

    NodeA --> IngressCheck
    NodeB --> IngressCheck
    NodeC --> IngressCheck

    IngressCheck --> DvpEngine
    DvpEngine --> FsmCompute

    FsmCompute -->|"幾何共識殘差 e <= 0.08"| CommitSync["🏆 提交全域確定性位姿 (Quorum >= 67%)"]
    FsmCompute -->|"0.08 < e <= 0.15"| DynamicDamping["🛡️ 觸發 1.35x 叢集剛性阻尼抑制震盪"]
    FsmCompute -->|"拜占庭發散或逾時 > 50ms"| SplitBrainFreeze["🚨 觸發 CLUSTER_FREEZE 防腦裂抱閘"]

    CommitSync --> Governance["Phase 4: 跨節點 ZDR 物理銷毀 (0.00MB) & WORM SHA-256 存證"]
    DynamicDamping --> Governance
    SplitBrainFreeze --> Fallback["切入各節點單機 ASIL-D 安全降級態"]

```

### 圖二：全生命週期時序互動流向圖 (sequenceDiagram)

```mermaid
   sequenceDiagram
    autonumber
    actor Leader as 🚗 節點 A (集群 Leader)
    actor Follower as 🚙 節點 B (集群 Follower)
    participant Demux as ⚡ gPTP 時空解複用
    participant DvP as 🔒 DvP 原子鎖定原語
    participant FSM as ⚙️ 共識狀態機 (Runner A)
    participant ZDR as 🔒 ZDR 物理銷毀引擎

    Leader->>Demux: 廣播本週期推薦位姿提案 (Proposal Hash, T0)
    Follower->>Demux: 回傳觀測殘差矩陣與投票 (Vote Frame, T0+dt)
    Demux->>DvP: 驗收時間戳 (|dt| <= 2.0ms) 並執行雙向狀態預鎖 (Pre-Lock)
    alt 時間戳超標 > 2.0ms 或簽章不符
        DvP->>DvP: 觸發逾時原子回滾 (Atomic Reclaim)，拋棄無效票
    else 投票法定人數 Quorum >= 67%
        DvP->>FSM: 移交集群共識特徵指標 e_consensus
        alt e_consensus <= 0.08 (標稱收斂)
            FSM->>FSM: 標稱 1.0x 阻尼推進，狀態標記 COMMIT_READY
        else 0.08 < e_consensus <= 0.15 (幾何微發散)
            FSM->>FSM: 躍遷 DAMPED_WARNING，強制 1.35x 剛性阻尼衰減
        else 異常拜占庭節點或持續發散 > 3 幀
            FSM->>FSM: 觸發 CLUSTER_FREEZE 抱閘，下發單機煞停 Safe-State
        end
        FSM->>Leader: 廣播全域確認態 (Confirmed Commit)
        FSM->>Follower: 廣播全域確認態 (Confirmed Commit)
    end
    FSM->>ZDR: 觸發跨節點通訊中介快取物理清毀
    ZDR->>ZDR: 雙重覆寫置零 (0xAA -> 0x00) 並斷言 weakref is None
    ZDR-->>FSM: 確證記憶體殘留 0.000000 MB，簽發 WORM SHA-256 存證

```

### 圖三：ASIL-D 叢集防腦裂狀態機躍遷圖 (stateDiagram-v2)

```mermaid
   stateDiagram-v2
    [*] --> CLUSTER_STANDBY: 叢集啟動 / 節點拓撲探索完成
    CLUSTER_STANDBY --> INGRESS_POLL: 接收各節點觀測特徵與投票提案
    
    INGRESS_POLL --> PROPOSAL_LOCK: 時鐘偏差 <= 2.0ms 且法定人數 Quorum >= 67%
    INGRESS_POLL --> CLUSTER_FREEZE: 叢集網路分區 (Partition) 或腦裂警報
    
    PROPOSAL_LOCK --> DAMPED_SYNC: 共識殘差 0.08 < e <= 0.15 (啟用 1.35x 剛性阻尼)
    PROPOSAL_LOCK --> ATOMIC_COMMIT: 標稱共識達成 (e <= 0.08, 1.0x 阻尼)
    
    DAMPED_SYNC --> ATOMIC_COMMIT: 阻尼抑制後特徵平滑收斂
    DAMPED_SYNC --> CLUSTER_FREEZE: 連續 3 幀殘差 e > 0.15 (抱閘鎖死)
    
    ATOMIC_COMMIT --> GOVERNANCE_ZDR: DvP 雙向交付解鎖 / 廣播最終狀態
    GOVERNANCE_ZDR --> CLUSTER_STANDBY: ZDR 物理銷毀 0.00MB 覆核，等待下一輪
    
    CLUSTER_FREEZE --> CLUSTER_STANDBY: 故障節點隔離並重構 Quorum (FTTI <= 50ms)

```

### 圖四：顯存熔斷、拜占庭防護與安全邊界防衛圖 (graph LR)

```mermaid
   graph LR
    subgraph VRAM_Ceiling["顯存天花板監控 (VRAMGuard)"]
        V1["軟告警線: 各節點 <= 45.0 GiB (90%)<br/>觸發通訊中介緩衝垃圾回收"]
        V2["硬熔斷線: 任意節點 > 50.0 GiB (100%)<br/>硬性熔斷叢集大模型計算，退回輕量模式"]
    end

    subgraph Consensus_Boundaries["共識合約門檻"]
        B1["法定投票人數: Quorum >= 67% (BFT 安全閥)"]
        B2["時鐘同步容差: clock_skew <= 2.0 ms"]
        B3["共識殘差指標: e <= 0.08 (警戒 0.15)"]
        B4["單幀報文上限: Payload <= 64 KB"]
    end

    subgraph Protective_Actions["防禦處置動作"]
        P1["1.35x 集群剛性自適應阻尼"]
        P2["DvP 原子回滾 (Atomic Reclaim)"]
        P3["CLUSTER_FREEZE 原地煞停抱閘"]
        P4["ZDR 雙重覆寫 (0xAA -> 0x00) 0.00MB 清毀"]
    end

    Consensus_Boundaries --> Protective_Actions
    VRAM_Ceiling --> Protective_Actions

```
---

### 表一：系統資源調配、臨界邊界與防禦矩陣表

| 階段別 (Phase) | 核心監控指標與變數合約 | 標稱標準規格 (Nominal) | 臨界超標門檻 (Critical Limit) | 自動防禦處置動作 (Action) | Fallback 逃生路徑 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress**<br/>共識投票進港 | **叢集法定同意人數**<br/>(`cluster_quorum_ratio`) | >= 67.0% (BFT) | **< 67.0%**<br/>(節點失聯或分歧過大) | 拒絕推進當前週期位姿，保留前一有效確定態，避免腦裂。 | 切入單節點自主安全航位推算 |
| **Phase 1: Ingress**<br/>時空同步門禁 | **節點時鐘偏差**<br/>(`clock_skew_ms`) | <= 0.50 ms | **> 2.00 ms**<br/>(失去微秒級硬時鐘同步) | 判定該節點投票無效，自動從本輪共識權重清單中暫時除名。 | 退回本地單調計時器並通報告警 |
| **Phase 2: Staging**<br/>顯存安全天花板 | **節點運算顯存水位**<br/>(`vram_peak_gb`) | <= 45.0 GiB | **> 50.0 GiB**<br/>(任意節點顯存超標硬牆) | 觸發顯存看門狗熔斷，強制拒絕分配新通訊 Buffer，切換至輕量位姿報文。 | 降級為純座標精簡廣播模式 |
| **Phase 3: Compute**<br/>叢集動態阻尼 | **叢集幾何殘差指標**<br/>(`consensus_drift_e`) | e <= 0.08 | **0.08 < e <= 0.15**<br/>(節點間軌跡產生微發散) | 啟動自適應剛性阻尼，強制施加 **1.35x 阻尼衰減** 撫平叢集震盪。 | 全車隊平滑限速並縮減編隊間距 |
| **Phase 3: Compute**<br/>防腦裂抱閘鎖死 | **連續幾何嚴重發散**<br/>(`drift_breach_count`) | 連續超標 < 3 幀 | **e > 0.15 連續 3 幀**<br/>(叢集空間拓撲崩解) | 觸發 CLUSTER_FREEZE 抱閘鎖死，中斷位姿推進，下發安全煞停。 | 切入 ASIL-D 安全原地煞停模式 |
| **Phase 4: Governance**<br/>記憶體物理銷毀 | **ZDR 通訊緩衝殘留**<br/>(`zdr_residual_quota`) | 0.00 MB<br/>(`ref is None`) | **> 0.00 MB**<br/>(`ref is not None`) | 執行雙重覆寫 (0xAA -> 0x00) 原地置零，強制 `gc.collect()` 銷毀。 | 觸發硬性 Assert 阻斷進程防洩漏 |
| **Phase 4: Governance**<br/>審計合法性驗證 | **WORM 存證簽章**<br/>(`sha256_audit_seal`) | SHA-256 雜湊有效 | 雜湊校驗不符 / 分叉 | 阻斷特徵交付，簽發 WORM 事故存證日誌，通報海關拒簽。 | 凍結輸出並切入審計模式 |
V