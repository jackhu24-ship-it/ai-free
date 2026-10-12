## PHANToM GRID TECHNICAL SPECIFICATION WHITE PAPER

MODULE ID       : PG-NEXUS-CORE-M271
MODULE NAME     : nexus-master-orchestrator (全模組十二位一體中央總裝編排器)
ARCH LEVEL      : 05_中樞大腦與路由_Level3_Orchestrator/ / 01_頂層總綱與架構_Specs/
TARGET SPEC     : 01_頂層總綱與架構_Specs/SPEC_13_Nexus_Master_Orchestrator.md
UPSTREAM DEPS   : PG-MOD-01 ~ PG-MOD-12 全功能模組庫
EXECUTION PIPELINE: Ingress -> Multi-Stream Compute -> Cross-Domain Staging -> ASIL-D ZDR Governance
VALIDATION TASK : 12 大模組全鏈路資料流貫通與極限混沌容錯測試

---

## 圖一：系統總體拓撲圖 (System Topology)

```mermaid
graph TD
    subgraph Sensing_And_Anchor["感知與時空錨定層"]
        M1["PG-MOD-01: 4D 幾何錨定"]
        M6["PG-MOD-06: 邊緣感知流"]
        M11["PG-MOD-11: 分散式 PTP 同步"]
    end

    subgraph Core_Compute_Engine["核心運算與渲染層"]
        M2["PG-MOD-02: 神經外觀渲染"]
        M3["PG-MOD-03: 多卡管線排程"]
        M4["PG-MOD-04: 動態物理 Critic"]
    end

    subgraph Consensus_And_Vault["共識保險與調度層"]
        M7["PG-MOD-07: 叢集共識引擎"]
        M8["PG-MOD-08: PPM 冗餘保險庫"]
        M10["PG-MOD-10: 全系統動態調度器"]
    end

    subgraph Embodied_And_Output["具身控制與終端呈現層"]
        M5["PG-MOD-05: 具身 MCP 連接"]
        M9["PG-MOD-09: 提詞視覺化"]
        M12["PG-MOD-12: 邊緣自適應 HAL"]
    end

    subgraph Nexus_Master["PG-NEXUS-M271: 中央總裝編排大腦"]
        Nexus_Ingress["全域合約網關 Ingress"]
        Nexus_Sync["多流事件非阻塞同步樞紐"]
        Nexus_Gov["ASIL-D / ZDR 全域治理鏈"]
    end

    Sensing_And_Anchor --> Nexus_Ingress
    Nexus_Ingress --> Core_Compute_Engine
    Core_Compute_Engine --> Nexus_Sync
    Nexus_Sync --> Consensus_And_Vault
    Consensus_And_Vault --> Embodied_And_Output
    Embodied_And_Output --> Nexus_Gov

```

## 圖二：全生命週期時序圖 (End-to-End Lifecycle Sequence)

```mermaid
sequenceDiagram
    autonumber
    participant NEXUS as Nexus 總裝大腦 (M271)
    participant SENSE as 感知錨定 (MOD-01/06/11)
    participant COMP as 運算渲染 (MOD-02/03/04)
    participant GOV as 共識保險 (MOD-07/08/10)
    participant HAL as 具身執行 (MOD-05/09/12)
    participant ZDR as 全域 ZDR 銷毀中樞

    Note over NEXUS,HAL: [全系統 16.66ms 端到端主週期啟動]
    NEXUS->>SENSE: 發布 Tick 廣播 (PTP 偏差校準與點雲特徵入隊)
    SENSE-->>NEXUS: 感知姿態與時間戳 Ready
    
    NEXUS->>COMP: 觸發雙流重疊排程 (GPU DiT 降噪 + 物理殘差)
    COMP-->>NEXUS: 特徵張量與 Critic 阻尼 Ready (CUDA Event Barrier)
    
    NEXUS->>GOV: 提交分散式共識提案與 Merkle 狀態快照
    GOV-->>NEXUS: Quorum 達成與調度授權
    
    NEXUS->>HAL: 派發關節控制指令 (1kHz HAL) 與 3D 提詞幀
    HAL-->>NEXUS: 伺服回授正常與畫面 Present 完成

    alt 偵測到碰撞過載 (Torque > 85Nm) 或任一節點超時
        NEXUS->>ZDR: 廣播全系統 ASIL-D 熔斷
        ZDR->>HAL: 關節電子剎車抱閘
        ZDR->>NEXUS: 跨模組 32MB 共享緩衝區物理覆寫 (0xAA -> 0x00)
        ZDR-->>NEXUS: 存證封裝完成
    end

```

## 圖三：動態數值與阻尼狀態圖 (State Dynamics & Damping Control)

```mermaid
stateDiagram-v2
    [*] --> NexusColdBoot: 12 大模組握手註冊 / 記憶體池對齊
    
    NexusColdBoot --> PipelineNominal: 全模組心跳檢測通過 (All Modules Online)

    state PipelineNominal {
        [*] --> IngressCollect
        IngressCollect --> ParallelCompute: 時鐘與感知對齊 (< 1.0ms)
        ParallelCompute --> HalDispatch: 雙流同步與共識達標
        HalDispatch --> [*]
    }

    PipelineNominal --> ClusterDampedThrottle: 延遲微抖動 (總延遲 16.6ms ~ 20.0ms)

    state ClusterDampedThrottle {
        [*] --> InjectGlobalDamping
        InjectGlobalDamping --> ThrottleFps: 注入 1.35x 全域動態平滑阻尼
        ThrottleFps --> [*]
    }

    ClusterDampedThrottle --> PipelineNominal: 管線週期回落 (< 16.6ms)

    PipelineNominal --> NexusFullSystemTrip: 碰撞過載 / 死鎖 / 網絡腦裂
    ClusterDampedThrottle --> NexusFullSystemTrip: 連續 3 幀違規

    state NexusFullSystemTrip {
        [*] --> HardwareEstop
        HardwareEstop --> GlobalZDRScrub: 關節抱閘鎖死
        GlobalZDRScrub --> SealAuditDump: 全域記憶體 0xAA/0x00 物理覆寫
    }

    NexusFullSystemTrip --> [*]: 全系統安全閉鎖停機

```

## 圖四：安全邊界與顯存熔斷圖 (Security Boundary & Memory Circuit Breaker)

```mermaid
graph LR
    subgraph Memory_Exchange_Pool["全模組共享記憶體交換域"]
        Fast_IPC["微內核無鎖事件環 [16 MB]"]
        Shared_Tensors["跨模組張量交換池 [16 MB]"]
    end

    subgraph System_Trip_Watchdog["全域看門狗硬邊界 (ASIL-D Watchdog)"]
        Nominal_Tick["綠區: 標稱端到端週期<br/>Tick <= 16.6 ms"]
        Degrade_Tick["黃區: 全域動態阻尼<br/>16.6 ms < Tick <= 20.0 ms"]
        Tripwire_Tick["紅區: 全系統硬熔斷<br/>Tick > 50.0 ms / Torque > 85 Nm"]
    end

    subgraph Global_Safe_Halt["全系統安全防護動作 (Hardware Fail-Safe)"]
        Engage_E_Stop["關節電子急停抱閘"]
        Bitwise_Clean["全域顯存 0xAA 清零"]
        Halt_System["中央排程核心安全凍結"]
    end

    Fast_IPC --> Nominal_Tick
    Shared_Tensors --> Nominal_Tick

    Nominal_Tick -->|排程震盪| Degrade_Tick
    Degrade_Tick -->|未收斂/過載| Tripwire_Tick

    Tripwire_Tick -->|觸發緊急防護| Global_Safe_Halt
    Global_Safe_Halt --> Engage_E_Stop
    Global_Safe_Halt --> Bitwise_Clean
    Global_Safe_Halt --> Halt_System

```

---

### 表一：系統資源調配、臨界邊界與防禦矩陣表

| 階段別 (Phase) | 核心監測指標 | 標稱安全區間 (Nominal) | 臨界溢出閾值 (Critical Limit) | 觸發防禦機制與熔斷動作 (Defense Policy) | 降級模式狀態 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress**<br/>全域時鐘與感知入隊 | **全系統 PTP 時鐘偏差**<br/>(`ptp_clock_offset_ns`) | <= 500 ns | **> 2000 ns**<br/>(跨節點硬體時鐘失步) | 注入 1.25x 晶振相位濾波阻尼，暫停高頻分散式協同，退回本機控制。 | 啟用時鐘平滑補償 |
| **Phase 1: Ingress**<br/>總線輸入品質 | **CAN-FD 總線丟包率**<br/>(`can_frame_loss_ratio`) | <= 0.1% | **> 5.0%**<br/>(總線嚴重干擾) | 調度頻率降至 250 Hz，廣播最近一幀安全阻尼姿態。 | 總線降頻保守運轉 |
| **Phase 2: Staging**<br/>跨模組張量緩衝 | **全系統交換顯存/記憶體**<br/>(`nexus_shm_allocated_mb`) | <= 64 MB | **> 128 MB**<br/>(跨模組內存洩漏) | 凍結新增佇列配發，啟動全模組即時 GC 與純量裸指標傳遞。 | 停用動態隊列緩衝 |
| **Phase 3: Compute**<br/>端到端全鏈路排程 | **端到端總調度週期**<br/>(`e2e_pipeline_tick_ms`) | <= 16.66 ms (60 FPS) | **> 20.0 ms**<br/>(幀率跌破 50 FPS) | 全域廣播 1.35x 動態物理阻尼，關閉 3D 視覺複雜特效，維持核心控制迴路。 | 全系統動態節流 |
| **Phase 3: Compute**<br/>具身終端伺服力矩 | **關節負載力矩**<br/>(`joint_applied_torque_nm`) | <= 60.0 Nm | **> 85.0 Nm**<br/>(實體撞擊超載) | 判定實體碰撞，觸發 ASIL-D 硬體級急停 (E-STOP)，下發電子剎車清零力矩並抱閘。 | 關節急停抱閘鎖定 |
| **Phase 4: Governance**<br/>全域熔斷與 ZDR | **全域安全熔斷旗標**<br/>(`nexus_emergency_halt`) | False (正常運轉) | **True**<br/>(全系統故障觸發) | 啟動全系統 ZDR：32MB 共享緩衝區以 0xAA -> 0x00 物理覆寫清零，生成總封頂 Merkle 審計碼。 | 全系統安全關機鎖死 |

