# PHANToM Grid 技術白皮書：embodied-action-controller
模組代號 : PG-MOD-11-ACT
架構階層 : 04_功能模組庫_Level2_Modules/embodied_action_controller/ / 01_頂層總綱與架構_Specs
上游依賴 : dynamic-physics-critic (PG-MOD-04), mcp-connector (PG-MOD-05), cognitive-reasoning (PG-MOD-10-COG)

---

## 圖一：系統總體拓撲圖 (System Topology)

```mermaid
graph TD
    subgraph Upstream_Planning["上游認知與軌跡規劃 (Upstream Cognitive & Trajectory)"]
        CogBrain["PG-MOD-10-COG 認知推理大腦"]
        MCPTool["PG-MOD-05 具身 MCP 連接器"]
        Critic["PG-MOD-04 物理 Critic 評估器"]
    end

    subgraph Controller_Core["PG-MOD-11-ACT: 具身動作控制器微內核"]
        direction TB
        Kinematics_Engine["6-DOF 逆運動學與動力學解算器<br/>(Inverse Kinematics & Dynamics)"]
        SVD_Monitor["SVD 奇異值監控與條件數分析<br/>(Jacobian Condition Monitor)"]
        Damping_Arbiter["1.35x 剛性幾何運動阻尼仲裁器<br/>(Rigid Damping Arbiter)"]
        Torque_Clamper["85.0 Nm 扭矩邊界與 Jerk 箝位器<br/>(Torque & Jerk Limiter)"]
    end

    subgraph Actuator_Sinks["底層執行機構與治理門禁 (Actuators & Governance)"]
        Motor_Bus["CAN-FD / EtherCAT 關節馬達總線"]
        ESTOP_Relay["50ms FTTI ASIL-D 抱閘繼電器"]
        ZDR_Gate["ZDR 0.00MB 物理銷毀審計<br/>(0xAA -> 0x00 Scrub)"]
    end

    CogBrain --> Kinematics_Engine
    MCPTool --> Kinematics_Engine
    Critic --> SVD_Monitor

    Kinematics_Engine --> SVD_Monitor
    SVD_Monitor --> Damping_Arbiter
    Damping_Arbiter --> Torque_Clamper

    Torque_Clamper -->|標稱/阻尼平滑| Motor_Bus
    SVD_Monitor -.->|極限奇異 sigma > 25.0| ESTOP_Relay
    Motor_Bus --> ZDR_Gate
```

## 圖二：全生命週期時序圖 (End-to-End Lifecycle Sequence)

```mermaid
sequenceDiagram
    autonumber
    participant PLAN as 軌跡規劃輸入
    participant IK as 逆運動學解算器
    participant SVD as SVD 奇異點監控
    participant DAMP as 1.35x 阻尼仲裁器
    participant HAL as 關節驅動馬達
    participant GOV as 治理與 ZDR 審計

    PLAN->>IK: 下發 6 關節目標姿態與扭矩
    IK->>SVD: 計算雅可比矩陣奇異值條件數 (sigma)
    alt 條件數標稱平穩 (sigma <= 10.0)
        SVD->>DAMP: 維持 1.0x 標稱跟隨
        DAMP->>HAL: 輸出全額標稱扭矩 (<= 85 Nm)
    else 接近奇異點 (10.0 < sigma <= 25.0)
        SVD->>DAMP: 觸發 1.35x 剛性阻尼衰減
        DAMP->>HAL: 平滑輸出衰減扭矩，抑制關節劇烈衝擊
    else 極限奇異發散 (sigma > 25.0)
        SVD->>HAL: 觸發 ESTOP_LOCKDOWN 硬體抱閘急停 (扭矩歸零)
    end
    HAL->>GOV: 共享記憶體 0xAA -> 0x00 物理擦除
    GOV-->>HAL: 核發 ZDR 0.00MB 審計通過鋼印
```

## 圖三：動態數值與阻尼狀態圖 (State Dynamics & Damping Control)

```mermaid
stateDiagram-v2
    [*] --> Standby: 動作控制器內核就緒
    Standby --> Ingress: 接收控制幀 (Payload <= 64KB)
    Ingress --> Staging: 顯存警戒檢測 (VRAM <= 50GB)
    
    state Computing {
        [*] --> SVDAnalysis
        SVDAnalysis --> NominalDrive: 標稱姿態 (sigma <= 10.0)
        SVDAnalysis --> DampedDrive: 奇異過渡 (10.0 < sigma <= 25.0)
        SVDAnalysis --> EstopTrip: 極限發散 (sigma > 25.0)
        DampedDrive --> Apply135Damping: 啟用 1.35x 運動阻尼
        Apply135Damping --> [*]
        NominalDrive --> [*]
    }

    Staging --> Computing: 進入動力學解算
    Computing --> EmergencyTrip: 觸發 ESTOP_LOCKDOWN 抱閘急停
    Computing --> Governance: 解算完成，進入 ZDR 審計
    
    state Governance {
        [*] --> BitwiseScrub
        BitwiseScrub --> AssertZeroResidue: 0xAA -> 0x00 物理擦除
        AssertZeroResidue --> [*]: weakref is None
    }

    Governance --> Dispatched: 核發 SHA-256 狀態鏈指紋
    Dispatched --> [*]
    EmergencyTrip --> [*]: 硬體繼電器斷電，安全停機
```

## 圖四：安全邊界與顯存熔斷圖 (Security Boundary & Memory Circuit Breaker)

```mermaid
graph LR
    subgraph Ingress_Boundary["輸入安全檢驗區"]
        Size_Limit["幀大小上限: 64 KB"]
        VRAM_Guard["顯存熔斷: 50.0 GiB"]
    end

    subgraph Dynamics_Boundary["關節動力學防護區"]
        Torque_Limit["扭矩上限: 85.0 Nm"]
        Jerk_Limit["加加速度上限: 15.0 rad/s³"]
    end

    subgraph SVD_Boundary["奇異值警戒防線"]
        Nominal_Zone["標稱綠區: sigma <= 10.0 (1.0x 阻尼)"]
        Warning_Zone["黃色警區: 10.0 < sigma <= 25.0 (1.35x 阻尼)"]
        Estop_Zone["紅色熔斷: sigma > 25.0 (ESTOP 抱閘急停)"]
    end

    Size_Limit --> Dynamics_Boundary
    VRAM_Guard --> Dynamics_Boundary
    Dynamics_Boundary --> SVD_Boundary
```

---

### 表一：系統資源調配、臨界邊界與防禦矩陣表

| 階段別 (Phase) | 核心監測指標 | 標稱安全區間 (Nominal) | 臨界溢出閾值 (Critical Limit) | 觸發防禦機制與熔斷動作 (Defense Policy) | 降級模式狀態 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress**<br/>指令幀解析 | **控制幀大小**<br/>(`payload_bytes`) | $\le 4\text{ KB}$ | **$> 64\text{ KB}$** | 觸發 `-32600` 異常中斷，拒絕超標數據入隊。 | 丟棄控制幀 |
| **Phase 2: Staging**<br/>顯存防線 | **GPU VRAM 佔用**<br/>(`vram_usage_gb`) | $\le 35.0\text{ GiB}$ | **$> 50.0\text{ GiB}$** | 觸發看門狗 `-32000` 熔斷，凍結新增動力學計算。 | 暫停控制循環 |
| **Phase 3: Control Loop**<br/>循環響應延遲 | **控制循環延遲**<br/>(`loop_latency_ms`) | $\le 1.0\text{ ms}$ | **$> 2.0\text{ ms}$** | 超過標稱預算時執行歷史指令外推，防止控制總線抖動。 | 歷史指令外推 |
| **Phase 3: Dynamics**<br/>關節額定扭矩 | **關節輸出扭矩**<br/>(`output_torque_nm`) | $\le 60.0\text{ Nm}$ | **$> 85.0\text{ Nm}$** | 剛性 Clamping 箝位於 $\pm 85.0\text{ Nm}$，防止減速機齒輪崩齒。 | 扭矩飽和限制 |
| **Phase 3: Kinematics**<br/>雅可比條件數 | **SVD 條件數**<br/>(`jacobian_condition`) | $\le 10.0$ | **$> 25.0$** (奇異點) | $10 < \sigma \le 25$ 啟動 $1.35\times$ 剛性阻尼；超限 $25$ 觸發 ESTOP 抱閘。 | 阻尼衰減/抱閘 |
| **Phase 4: Governance**<br/>ZDR 物理銷毀 | **堆記憶體殘留**<br/>(`heap_residue_mb`) | $0.00\text{ MB}$ | **$> 0.00\text{ MB}$** | 執行 `0xAA -> 0x00` 物理覆寫清零，確保 weakref 徹底銷毀。 | 阻斷放行憑證 |
