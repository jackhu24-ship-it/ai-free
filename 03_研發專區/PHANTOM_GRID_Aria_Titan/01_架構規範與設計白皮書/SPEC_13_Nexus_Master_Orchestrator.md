# PHANToM Grid 技術白皮書：中央總裝編排大腦 (PG-NEXUS-CORE)

**模組代號**：PG-NEXUS-CORE  
**抽屜路徑**：05_中樞大腦與路由_Level3_Orchestrator/  
**規範版本**：v2.4.0-phantom  
**上游依賴**：PG-MOD-01 ~ PG-MOD-12 全功能模組庫  

---

### 圖一：系統總體架構與拓撲圖 (System Topology)

```mermaid
graph TD
    subgraph Sensing_And_Anchor["[感知與時空錨定層]"]
        M1["PG-MOD-01: 4D 幾何錨定"]
        M6["PG-MOD-06: 邊緣感知流"]
        M11["PG-MOD-11: 分散式 PTP 同步"]
    end

    subgraph Core_Compute_Engine["[核心運算與渲染層]"]
        M2["PG-MOD-02: 神經外觀渲染"]
        M3["PG-MOD-03: 多卡管線排程"]
        M4["PG-MOD-04: 動態物理 Critic"]
    end

    subgraph Consensus_And_Vault["[共識保險與調度層]"]
        M7["PG-MOD-07: 叢集共識引擎"]
        M8["PG-MOD-08: PPM 冗餘保險庫"]
        M10["PG-MOD-10: 全系統動態調度器"]
    end

    subgraph Embodied_And_Output["[具身控制與終端呈現層]"]
        M5["PG-MOD-05: 具身 MCP 連接"]
        M9["PG-MOD-09: 提詞視覺化"]
        M12["PG-MOD-12: 邊緣自適應 HAL"]
    end

    subgraph Nexus_Master["[PG-NEXUS-CORE: 中央總裝編排大腦]"]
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

### 圖二：全生命週期時序圖 (End-to-End Lifecycle Sequence)

```mermaid

    sequenceDiagram
    autonumber
    participant NEXUS as Nexus 總裝大腦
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

### 圖三：動態數值與阻尼狀態圖 (State Dynamics & Damping Control)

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

### 圖四：安全邊界、顯存熔斷與排版隔離圖 (Security Boundaries & Circuit Breaker)

```mermaid 
graph LR
    subgraph Operational_Boundaries["[運算與排程邊界]"]
        OB1["端到端調度延遲: <= 16.66ms (60 FPS)"]
        OB2["全域時鐘偏差: <= 500ns (PTP 同步)"]
        OB3["關節安全負載扭矩: <= 85.0 Nm"]
    end

    subgraph Hardware_Limits["[硬體與顯存紅線]"]
        HL1["顯存集體熔斷紅線: 50.0 GiB"]
        HL2["跨模組共享內存上限: 32.0 MB"]
    end

    subgraph System_Responses["[防禦處置動作]"]
        SR1["注入 1.35x 全域動態物理阻尼"]
        SR2["硬體級 E-STOP 抱閘並電流歸零"]
        SR3["全域 ZDR 雙重覆寫 (0xAA -> 0x00)"]
    end

    OB1 --> SR1
    OB3 --> SR2
    HL1 --> SR3
    HL2 --> SR3
```

---

### 表一：系統資源調配、臨界邊界與防禦矩陣表

| 階段別 (Phase) | 核心監控指標 (Metric) | 正常工作規格 (Nominal Spec) | 臨界超標門檻 (Critical Boundary) | 自動防禦處置動作 (Action) | Fallback 逃生路徑 (Fallback Protocol) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress** | 關節負載扭矩 | $\le 45.0\text{ Nm}$ | **$> 85.0\text{ Nm}$ (碰撞過載)** | 立即下發 0.0A 電流並鎖死機械抱閘 | 觸發硬體級全域 ASIL-D E-STOP |
| **Phase 1: Ingress** | 全域顯存水位 | $\le 45.0\text{ GiB}$ | **$> 50.0\text{ GiB}$ (硬熔斷)** | 阻斷新輸入請求，拋出熔斷異常 | 凍結在最後已知安全姿態 |
| **Phase 2: Staging** | 跨模組交換顯存 | $\le 24.0\text{ MB}$ | **$> 32.0\text{ MB}$ (溢位)** | 自動切換為純量裸指標傳遞防禦 | 降級為低頻姿態特徵廣播 |
| **Phase 3: Compute** | 端到端調度延遲 | $\le 16.66\text{ ms}$ (60 FPS) | **$> 20.0\text{ ms}$ (掉幀抖動)** | 廣播注入 **$1.35\times$ 全域動態平滑阻尼** | 降採樣非關鍵感知流 |
| **Phase 4: Governance**| 物理銷毀與殘留 | 殘留量 $= 0\text{ bytes}$ | 弱引用指針殘留 $> 0$ | 執行雙重位元物理覆寫 (`0xAA` $\rightarrow$ `0x00`) | 強制 GC 收集並觸發崩潰轉儲 |