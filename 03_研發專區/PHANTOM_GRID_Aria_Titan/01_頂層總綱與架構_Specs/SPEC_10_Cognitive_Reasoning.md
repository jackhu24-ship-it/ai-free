# PHANToM Grid 技術白皮書：cognitive-reasoning
模組代號 : PG-MOD-10-COG
架構階層 : 04_功能模組庫_Level2_Modules/cognitive_reasoning/ / 01_頂層總綱與架構_Specs
上游依賴 : 4d-spatiotemporal-anchor (PG-MOD-01), dynamic-physics-critic (PG-MOD-04), edge-perception-stream (PG-MOD-06), mcp-connector (PG-MOD-05)

---

## 圖一：系統總體拓撲圖 (System Topology)

```mermaid
graph TD
    subgraph Sensing_Ingress["多模態感知與總線輸入 (Sensing & Bus Ingress)"]
        LiDAR["LiDAR 光達測距點雲"]
        CAN["CAN-FD 輪速與底盤總線"]
        IMU["6 軸慣導 IMU 加速度"]
        Stereo["雙目立體相機幾何姿態"]
    end

    subgraph Cognitive_Core["PG-MOD-10-COG: 雙速神經認知推理大腦"]
        direction TB
        Kinematics_Gate["Kinematics Gate 物理合理性互鎖<br/>(幽靈剎車防護)"]
        Fast_Path["Fast-Path 微秒級碰撞逃逸錐<br/>(Collision Cone Escape < 5ms)"]
        Slow_Path["Slow-Path 三次樣條軌跡生成<br/>(Cubic Spline Corridor < 50ms)"]
        Damping_Arbiter["1.35x 自適應剛性阻尼仲裁器<br/>(Rigid Damping Arbiter)"]
    end

    subgraph Governance_Sinks["安全治理與熔斷終點 (Governance & Sinks)"]
        ZDR_Poison_Gate["ZDR 0.00MB 物理清零<br/>(0xAA -> 0x00 Scrub)"]
        FTTI_Brake["50ms FTTI ASIL-D 硬體抱閘<br/>(Emergency E-STOP)"]
        HAL_Actuator["Level 2 HAL 執行機構總線"]
    end

    LiDAR --> Kinematics_Gate
    CAN --> Kinematics_Gate
    IMU --> Kinematics_Gate
    Stereo --> Damping_Arbiter

    Kinematics_Gate -->|驗證真目標| Fast_Path
    Kinematics_Gate -.->|幽靈訊號過濾| Slow_Path
    Fast_Path --> Damping_Arbiter
    Slow_Path --> Damping_Arbiter

    Damping_Arbiter -->|幾何超限 e > 0.15| FTTI_Brake
    Damping_Arbiter -->|正常逃逸/排程| HAL_Actuator
    HAL_Actuator --> ZDR_Poison_Gate
```

## 圖二：全生命週期時序圖 (End-to-End Lifecycle Sequence)

```mermaid
sequenceDiagram
    autonumber
    participant SENS as 感知輸入源 (LiDAR/CAN/IMU)
    participant GATE as Kinematics Gate (互鎖門禁)
    participant FAST as Fast-Path 逃逸錐
    participant SLOW as Slow-Path 樣條規劃
    participant GOV as 治理與 ZDR 審計
    participant HAL as 執行機構

    SENS->>GATE: 傳入光達距離 (10m) ✕ 輪速 (100km/h) ✕ IMU (0g)
    alt 判定為光影幽靈雜訊 (Kinematics Mismatch)
        GATE-->>SLOW: 標記 PHANTOM_OBSTACLE_FILTERED，維持當前車道
        SLOW->>HAL: 輸出舒適平滑巡航軌跡
    else 判定為真實物理障礙物
        GATE->>FAST: 觸發微秒級碰撞逃逸錐解算 (< 5ms)
        FAST->>HAL: 輸出動態轉向角與 -4.5m/s² 減速度
    end
    HAL->>GOV: 記憶體寫入 0xAA -> 0x00，驗證 weakref is None
    GOV-->>HAL: 核發 ZDR 0.00MB 放行雜湊憑證
```

## 圖三：動態數值與阻尼狀態圖 (State Dynamics & Damping Control)

```mermaid
stateDiagram-v2
    [*] --> Standby: 記憶體環與狀態機就緒
    Standby --> Ingress: 接收推論工單 (Payload <= 64KB)
    Ingress --> Staging: 顯存警戒檢測 (VRAM <= 50GB)
    
    state Computing {
        [*] --> KinematicsAudit
        KinematicsAudit --> FastEscape: 真實緊迫障礙物 (< 20m)
        KinematicsAudit --> NominalCruise: 感知一致且無障礙
        KinematicsAudit --> GhostFiltered: 幽靈假目標過濾
        FastEscape --> Apply135Damping: 啟用 1.35x 剛性幾何阻尼
        NominalCruise --> [*]
        GhostFiltered --> [*]
        Apply135Damping --> [*]
    }

    Staging --> Computing: 進入雙速推理管線
    Computing --> EmergencyTrip: 幾何嚴重漂移 (e > 0.15) / 50ms 超時
    Computing --> Governance: 推理完成，進入 ZDR 審計
    
    state Governance {
        [*] --> BitwiseScrub
        BitwiseScrub --> AssertZeroResidue: 0xAA -> 0x00 物理覆寫
        AssertZeroResidue --> [*]: weakref is None
    }

    Governance --> Dispatched: 核發 SHA-256 狀態鏈指紋
    Dispatched --> [*]
    EmergencyTrip --> [*]: FTTI 硬體 E-STOP 抱閘停機
```

## 圖四：安全邊界與顯存熔斷圖 (Security Boundary & Memory Circuit Breaker)

```mermaid
graph LR
    subgraph Ingress_Boundary["輸入安全檢驗區"]
        Size_Limit["封包上限: 64 KB"]
        VRAM_Guard["顯存熔斷: 50.0 GiB"]
    end

    subgraph Kinematics_Boundary["物理合理性互鎖區"]
        Doppler_Check["多普勒頻移核對"]
        IMU_Sync["慣導衝擊加速度核對"]
    end

    subgraph Damping_Boundary["動態阻尼警戒線"]
        Nominal_Zone["標稱綠區: e <= 0.08 (1.0x 阻尼)"]
        Warning_Zone["黃色警區: 0.08 < e <= 0.15 (1.35x 阻尼)"]
        Brake_Zone["紅色熔斷: e > 0.15 (2.5x 抱閘 E-STOP)"]
    end

    Size_Limit --> Kinematics_Boundary
    VRAM_Guard --> Kinematics_Boundary
    Kinematics_Boundary --> Damping_Boundary
```

---

### 表一：系統資源調配、臨界邊界與防禦矩陣表

| 階段別 (Phase) | 核心監測指標 | 標稱安全區間 (Nominal) | 臨界溢出閾值 (Critical Limit) | 觸發防禦機制與熔斷動作 (Defense Policy) | 降級模式狀態 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress**<br/>工單解析 | **封包大小**<br/>(`raw_payload_size`) | $\le 4\text{ KB}$ | **$> 64\text{ KB}$** | 觸發 JSON-RPC `-32600` 異常中斷，拒絕髒數據入隊。 | 丟棄該工單 |
| **Phase 2: Staging**<br/>顯存防線 | **GPU VRAM 佔用**<br/>(`vram_usage_gb`) | $\le 35.0\text{ GiB}$ | **$> 50.0\text{ GiB}$** | 觸發看門狗 `-32000` 熔斷，凍結新增張量分配。 | 暫停推理任務 |
| **Phase 3: Fast-Path**<br/>微秒級逃逸 | **推理延遲**<br/>(`fast_path_latency_ms`) | $\le 1.0\text{ ms}$ | **$> 5.0\text{ ms}$** | 超過標稱預算時降級採用歷史最優逃逸軌跡，防止總線延遲堆疊。 | 歷史軌跡前饋 |
| **Phase 3: Sensor Gate**<br/>幽靈剎車防護 | **跨感測差異**<br/>(`sensor_divergence_pct`) | $\le 5\%$ | **$> 80\%$** (幽靈假訊號) | 物理門禁自動過濾光影假目標，維持安全巡航，杜絕幽靈剎車。 | 標記假目標過濾 |
| **Phase 3: Epipolar**<br/>幾何姿態對齊 | **幾何對極殘差**<br/>(`epipolar_drift_e`) | $\le 0.08$ | **$> 0.15$** (極限發散) | 動態啟動 $1.35\times$ 剛性幾何阻尼；超限 $0.15$ 觸發 $50\text{ms}$ FTTI 硬抱閘。 | 自適應阻尼/抱閘 |
| **Phase 4: Governance**<br/>ZDR 物理銷毀 | **堆記憶體殘留**<br/>(`heap_residue_mb`) | $0.00\text{ MB}$ | **$> 0.00\text{ MB}$** | 執行 `0xAA -> 0x00` 物理擦除，強制 `gc.collect()` 確保 weakref 銷毀。 | 阻斷放行憑證 |
