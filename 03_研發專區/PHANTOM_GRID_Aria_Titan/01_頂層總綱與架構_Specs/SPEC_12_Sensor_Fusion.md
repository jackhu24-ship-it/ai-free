# PHANToM Grid 技術白皮書：sensor-fusion
模組代號 : PG-MOD-12-FUSION
架構階層 : 04_功能模組庫_Level2_Modules/sensor_fusion/ / 01_頂層總綱與架構_Specs
上游依賴 : edge-perception-stream (PG-MOD-06), distributed-ptp-sync (PG-MOD-11), 4d-spatiotemporal-anchor (PG-MOD-01)

---

## 圖一：系統總體拓撲圖 (System Topology)

```mermaid
graph TD
    subgraph Multi_Modal_Ingress["多模態異質感測器輸入 (Multi-Modal Sensors)"]
        Cam["立體雙目相機 (RGB / BBox)"]
        LiDAR["固態光達 (LiDAR Depth Cloud)"]
        Radar["毫米波雷達 (Doppler Velocity)"]
        PTP_Clock["IEEE 1588v2 PTP 納秒時鐘"]
    end

    subgraph Fusion_Core["PG-MOD-12-FUSION: 多模態卡爾曼融合微內核"]
        direction TB
        PTP_Guard["PTP 時鐘失步門禁檢驗<br/>(Skew Guard < 1.0ms)"]
        Bayesian_EKF["擴展卡爾曼 (EKF) 幾何解耦融合器<br/>(Multi-Sensor Bayesian Fuser)"]
        Damping_Arbiter["1.35x 剛性幾何阻尼仲裁器<br/>(Rigid Damping Arbiter)"]
        Confidence_Gate["信賴度加權與協方差門禁<br/>(Covariance Confidence Gate)"]
    end

    subgraph Downstream_Sinks["下游調度中樞與安全治理 (Downstream & Governance)"]
        Nexus_Brain["PG-NEXUS 泰坦中央總裝大腦"]
        FTTI_Brake["50ms FTTI ASIL-D 抱閘熔斷"]
        ZDR_Gate["ZDR 0.00MB 物理銷毀審計<br/>(0xAA -> 0x00 Scrub)"]
    end

    Cam --> PTP_Guard
    LiDAR --> PTP_Guard
    Radar --> PTP_Guard
    PTP_Clock --> PTP_Guard

    PTP_Guard --> Bayesian_EKF
    PTP_Guard -.->|PTP Skew > 1.0ms| FTTI_Brake
    Bayesian_EKF --> Damping_Arbiter
    Damping_Arbiter --> Confidence_Gate

    Confidence_Gate -->|高信賴融合輸出| Nexus_Brain
    Damping_Arbiter -.->|極限漂移 e > 0.15| FTTI_Brake
    Nexus_Brain --> ZDR_Gate
```

## 圖二：全生命週期時序圖 (End-to-End Lifecycle Sequence)

```mermaid
sequenceDiagram
    autonumber
    participant SENS as 相機/光達/雷達資料流
    participant PTP as PTP 時鐘海關
    participant FUSE as EKF 多模態融合器
    participant DAMP as 1.35x 剛性阻尼仲裁器
    participant NEXUS as 泰坦中樞大腦
    participant GOV as 治理與 ZDR 審計

    SENS->>PTP: 提交異質感測數據幀與 PTP 時間戳
    alt PTP 時序失步 (Skew > 1.0ms)
        PTP-->>FUSE: 觸發 PTP_DESYNC_DROP 拒絕入隊
    else PTP 時序精準同步 (Skew <= 1.0ms)
        PTP->>FUSE: 派工進行多模態空間幾何對齊
        FUSE->>DAMP: 解算對極幾何殘差 e
        alt 殘差標稱正常 (e <= 0.08)
            DAMP->>NEXUS: 輸出 1.0x 標稱融合狀態與高信賴度
        else 殘差突發抖動 (0.08 < e <= 0.15)
            DAMP->>NEXUS: 輸出 1.35x 剛性阻尼平滑融合狀態
        else 殘差極限超限 (e > 0.15)
            DAMP->>NEXUS: 觸發 EMERGENCY_DRIFT_STOP 抱閘
        end
    end
    NEXUS->>GOV: 共享顯存 0xAA -> 0x00 物理覆寫
    GOV-->>NEXUS: 核發 ZDR 0.00MB 放行雜湊印戳
```

## 圖三：動態數值與阻尼狀態圖 (State Dynamics & Damping Control)

```mermaid
stateDiagram-v2
    [*] --> Standby: 融合矩陣初始化
    Standby --> Ingress: 接收多源輸入幀 (Payload <= 64KB)
    Ingress --> Staging: 顯存水位檢測 (VRAM <= 50GB)
    
    state Computing {
        [*] --> PTPSyncAudit
        PTPSyncAudit --> EKFComputing: 時鐘對齊 (Skew <= 1.0ms)
        PTPSyncAudit --> DesyncDrop: 時鐘失步 (Skew > 1.0ms)
        EKFComputing --> NominalFusion: 幾何平穩 (e <= 0.08)
        EKFComputing --> DampedFusion: 幾何漂移 (0.08 < e <= 0.15)
        EKFComputing --> DriftStop: 極限超標 (e > 0.15)
        DampedFusion --> Apply135Damping: 啟用 1.35x 剛性幾何阻尼
        Apply135Damping --> [*]
        NominalFusion --> [*]
        DesyncDrop --> [*]
        DriftStop --> [*]
    }

    Staging --> Computing: 進入 EKF 多模態融合
    Computing --> EmergencyTrip: 觸發抱閘或顯存熔斷
    Computing --> Governance: 融合完成，進入 ZDR 審計
    
    state Governance {
        [*] --> BitwiseScrub
        BitwiseScrub --> AssertZeroResidue: 0xAA -> 0x00 物理擦除
        AssertZeroResidue --> [*]: weakref is None
    }

    Governance --> Dispatched: 核發 SHA-256 狀態鏈數位鋼印
    Dispatched --> [*]
    EmergencyTrip --> [*]: 安全隔離停機
```

## 圖四：安全邊界與顯存熔斷圖 (Security Boundary & Memory Circuit Breaker)

```mermaid
graph LR
    subgraph Ingress_Boundary["輸入與時鐘安全區"]
        Size_Limit["負載上限: 64 KB"]
        PTP_Limit["時鐘偏差: 1.0 ms"]
        VRAM_Guard["顯存熔斷: 50.0 GiB"]
    end

    subgraph Fusion_Boundary["融合協方差安全區"]
        Confidence_Min["最小信賴度: 0.85"]
        Latency_Limit["融合延遲: 2.0 ms"]
    end

    subgraph Damping_Boundary["幾何漂移警戒線"]
        Nominal_Zone["標稱綠區: e <= 0.08 (1.0x 阻尼)"]
        Warning_Zone["黃色警區: 0.08 < e <= 0.15 (1.35x 阻尼)"]
        Trip_Zone["紅色熔斷: e > 0.15 (抱閘急停)"]
    end

    Size_Limit --> Fusion_Boundary
    PTP_Limit --> Fusion_Boundary
    VRAM_Guard --> Fusion_Boundary
    Fusion_Boundary --> Damping_Boundary
```

---

### 表一：系統資源調配、臨界邊界與防禦矩陣表

| 階段別 (Phase) | 核心監測指標 | 標稱安全區間 (Nominal) | 臨界溢出閾值 (Critical Limit) | 觸發防禦機制與熔斷動作 (Defense Policy) | 降級模式狀態 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress**<br/>感測幀安檢 | **輸入幀大小**<br/>(`payload_bytes`) | $\le 4\text{ KB}$ | **$> 64\text{ KB}$** | 觸發 `-32600` 異常中斷，拒絕超標數據入隊。 | 丟棄該幀 |
| **Phase 1: Ingress**<br/>PTP 時鐘偏差 | **PTP 時間偏差**<br/>(`ptp_skew_ms`) | $\le 0.2\text{ ms}$ | **$> 1.0\text{ ms}$** | 判定多感測器時間失步，啟動 `PTP_DESYNC_DROP` 隔離丟棄。 | 時鐘失步隔離 |
| **Phase 2: Staging**<br/>顯存防線 | **GPU VRAM 佔用**<br/>(`vram_usage_gb`) | $\le 35.0\text{ GiB}$ | **$> 50.0\text{ GiB}$** | 觸發看門狗 `-32000` 熔斷，凍結新增融合運算。 | 暫停融合任務 |
| **Phase 3: Compute**<br/>融合延遲 | **融合解算延遲**<br/>(`fusion_latency_ms`) | $\le 1.0\text{ ms}$ | **$> 2.0\text{ ms}$** | 超標時採用前一有效幀先驗預測外推，防止總線延遲堆疊。 | 先驗預測外推 |
| **Phase 3: Epipolar**<br/>幾何姿態對齊 | **幾何對極殘差**<br/>(`epipolar_drift_e`) | $\le 0.08$ | **$> 0.15$** (極限發散) | $0.08 < e \le 0.15$ 啟用 $1.35\times$ 剛性阻尼；超限 $0.15$ 觸發抱閘。 | 自適應阻尼/抱閘 |
| **Phase 4: Governance**<br/>ZDR 物理銷毀 | **堆記憶體殘留**<br/>(`heap_residue_mb`) | $0.00\text{ MB}$ | **$> 0.00\text{ MB}$** | 執行 `0xAA -> 0x00` 物理擦除清零，確保 weakref 銷毀。 | 阻斷放行憑證 |
