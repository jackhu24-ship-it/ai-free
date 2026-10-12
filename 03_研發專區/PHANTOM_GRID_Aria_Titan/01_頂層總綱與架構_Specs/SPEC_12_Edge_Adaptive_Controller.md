## PHANToM GRID TECHNICAL SPECIFICATION WHITE PAPER
MODULE ID       : PG-MOD-12-EDGE
MODULE NAME     : edge-adaptive-controller (邊緣自適應具身控制與硬體抽象層)
ARCH LEVEL      : 04_功能模組庫_Level2_Modules/edge_controller/
TARGET SPEC     : 01_頂層總綱與架構_Specs/SPEC_12_Edge_Adaptive_Controller.md
UPSTREAM DEPS   : PG-MOD-01 (4d-spatiotemporal-anchor)
                  PG-MOD-04 (dynamic-physics-critic)
                  PG-MOD-10 (system-orchestrator)
                  PG-MOD-11 (distributed-cluster-synchronizer)
CONTROL BUS     : CAN-FD / EtherCAT 亞毫秒級伺服關節閉環 (1.0 kHz Loop)
SAFETY/GOV      : ASIL-D 扭矩超限硬熔斷 / 奇異點逆運動學阻尼 / ZDR 緩衝覆寫

---

## 圖一：系統總體拓撲圖 (System Topology)

```mermaid
graph TD
    subgraph Upstream_Command_Domain["上游時空規劃中樞"]
        Anchor_4D["PG-MOD-01: 4D 時空錨定軌跡"]
        Critic_Gate["PG-MOD-04: 物理 Critic 安全門禁"]
        Orch_Bus["PG-MOD-10: 全系統調度總線"]
    end

    subgraph Edge_HAL_Core["PG-MOD-12: 具身控制與硬體抽象核心"]
        direction TB
        IK_Engine["阻尼逆運動學解算器<br/>Damped IK & Jacobian Solver"]
        Torque_Limiter["ASIL-D 扭矩監控與防護<br/>Torque Limiter & Clamper"]
        HAL_Driver["CAN-FD / EtherCAT 總線驅動<br/>Real-Time Bus Master"]
        State_Estimator["關節狀態卡爾曼估計器<br/>Joint State Kalman Estimator"]
    end

    subgraph Hardware_Actuators["實體伺服關節與驅動器群"]
        Motor_1["關節 1 伺服電機 (CAN-FD Node 0x11)"]
        Motor_2["關節 2 伺服電機 (CAN-FD Node 0x12)"]
        Motor_N["關節 N 伺服電機 (EtherCAT Slave)"]
    end

    subgraph Safety_Sinks["安全熔斷與防禦閘門"]
        Collision_Breaker["碰撞衝擊硬熔斷中樞<br/>Impact Emergency Stop"]
        ZDR_Command_Scrub["ZDR 指令緩衝擦除閘門<br/>Command Buffer Scrub"]
        Audit_Ledger["關節軌跡不可篡改日誌<br/>Joint Telemetry Ledger"]
    end

    Anchor_4D --> IK_Engine
    Critic_Gate --> Torque_Limiter
    Orch_Bus --> IK_Engine

    IK_Engine --> Torque_Limiter
    Torque_Limiter --> HAL_Driver
    HAL_Driver --> Motor_1
    HAL_Driver --> Motor_2
    HAL_Driver --> Motor_N

    Motor_1 -.->|反饋位置/扭矩| State_Estimator
    Motor_2 -.->|反饋位置/扭矩| State_Estimator
    State_Estimator --> IK_Engine

    Torque_Limiter -.->|"扭矩突增 > 85Nm"| Collision_Breaker
    Collision_Breaker --> ZDR_Command_Scrub
    State_Estimator --> Audit_Ledger

```

## 圖二：全生命週期時序圖 (End-to-End Lifecycle Sequence)

```mermaid
sequenceDiagram
    autonumber
    participant ORCH as 調度器 (MOD-10)
    participant IK as 逆運動學引擎
    participant TORQUE as 扭矩監控器
    participant CAN as CAN-FD 總線
    participant MOTOR as 關節伺服電機
    participant ZDR as ZDR 熔斷中樞

    Note over ORCH,MOTOR: [1.0 kHz 控制週期 (1.0ms Budget)]
    ORCH->>IK: 輸入期望笛卡爾位姿 (SE3 Pose)
    IK->>IK: 奇異點條件數檢驗 (Cond < 50.0)
    IK->>TORQUE: 計算關節期望角度與前饋力矩
    TORQUE->>TORQUE: 校驗關節力矩 (Tau <= 60Nm)
    TORQUE->>CAN: 封裝 CAN-FD 控制訊號幀 (8-Byte Payload)
    CAN->>MOTOR: 總線廣播驅動關節運動

    MOTOR-->>CAN: 回傳編碼器位置與實際電流值
    CAN-->>IK: 關節回授狀態更新

    alt 偵測到外力衝擊碰撞 (Actual Torque > 85.0 Nm)
        CAN->>TORQUE: 負載突增警告
        TORQUE->>ZDR: 觸發碰撞緊急停機 (E-STOP)
        ZDR->>MOTOR: 下發電子剎車鎖死 (0x00 Current)
        ZDR->>CAN: 抹除環形指令佇列 (0xAA -> 0x00)
        ZDR-->>ORCH: 寫入碰撞故障碼 (Crash Dump)
    end
```

## 圖三：動態數值與阻尼狀態圖 (State Dynamics & Damping Control)

```mermaid
stateDiagram-v2
    [*] --> MotorStandby: 伺服節點上電握手 / 零位校準完畢
    
    MotorStandby --> TrajectoryTracking: 握手成功 (All Joint Nodes Ready)

    state TrajectoryTracking {
        [*] --> ComputeIK
        ComputeIK --> CheckTorqueLimit: 雅可比行列式正常
        CheckTorqueLimit --> DispatchBusFrame: 扭矩小於 60 Nm
        DispatchBusFrame --> [*]
    }

    TrajectoryTracking --> SingularityDamped: 接近運動學奇異點 (Cond >= 50.0)

    state SingularityDamped {
        [*] --> InjectJacobianDamping
        InjectJacobianDamping --> ClampVelocity: 啟用 1.35x 奇異點平滑阻尼
        ClampVelocity --> [*]
    }

    SingularityDamped --> TrajectoryTracking: 遠離奇異點 (Cond < 50.0)
    
    TrajectoryTracking --> EmergencyBrakeHalt: 碰撞超載 (Torque > 85.0 Nm)
    SingularityDamped --> EmergencyBrakeHalt: 通訊丟包率 > 5.0%

    state EmergencyBrakeHalt {
        [*] --> CutMotorPower
        CutMotorPower --> EngageMechanicalBrake: 抱閘鎖死
        EngageMechanicalBrake --> ZDRScrubCommandShm: 執行 0xAA/0x00 物理擦除
    }

    EmergencyBrakeHalt --> [*]: 具身硬體安全停機

```

## 圖四：安全邊界與顯存熔斷圖 (Security Boundary & Memory Circuit Breaker)

```mermaid
graph LR
    subgraph Bus_IO_Domain["即時總線通訊域 (CAN-FD / EtherCAT Ring)"]
        Cmd_Queue["即時軌跡佇列 [256-Depth Ring]"]
        Feedback_Buffer["編碼器狀態回饋池 [Pinned 4MB]"]
    end

    subgraph Joint_Safety_Boundary["關節負載安全警戒區 (ASIL-D Joint Guard)"]
        Safe_Zone["綠區: 正常運動負載<br/>Torque <= 60.0 Nm"]
        Warning_Zone["黃區: 阻尼減速區間<br/>60.0 Nm < Torque <= 85.0 Nm"]
        Halt_Zone["紅區: 碰撞硬熔斷停機<br/>Torque > 85.0 Nm / Loss > 5%"]
    end

    subgraph Hardware_Action["硬體級安全防護動作 (Fail-Safe Mechanism)"]
        Zero_Current["電流清零電子剎車"]
        Clear_Queue["總線緩衝區 0xAA 覆寫"]
        Lock_Joints["實體機械抱閘鎖定"]
    end

    Cmd_Queue --> Safe_Zone
    Feedback_Buffer --> Safe_Zone

    Safe_Zone -->|外力阻礙| Warning_Zone
    Warning_Zone -->|超過極限| Halt_Zone

    Halt_Zone -->|ASIL-D 剎車觸發| Hardware_Action
    Hardware_Action --> Zero_Current
    Hardware_Action --> Clear_Queue
    Hardware_Action --> Lock_Joints
```

---

### 表一：系統資源調配、臨界邊界與防禦矩陣表

| 階段別 (Phase) | 核心監測指標 | 標稱安全區間 (Nominal) | 臨界溢出閾值 (Critical Limit) | 觸發防禦機制與熔斷動作 (Defense Policy) | 降級模式狀態 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress**<br/>軌跡解析與逆向運動學 | **雅可比奇異條件數**<br/>(`jacobian_condition_number`) | <= 20.0 | **> 50.0**<br/>(接近運動學奇異點) | 注入 1.35x 阻尼最小二乘法 (DLS)，自動截斷高頻角速度指令，防止關節發散。 | 啟用奇異點平滑降速 |
| **Phase 1: Ingress**<br/>總線通訊品質 | **CAN-FD 幀丟包率**<br/>(`can_frame_loss_ratio`) | <= 0.1% | **> 5.0%**<br/>(總線嚴重干擾) | 降級控制頻率至 250 Hz，廣播最近一幀安全阻尼指令，預備切入抱閘。 | 總線降頻保守控制 |
| **Phase 2: Staging**<br/>指令緩衝佇列 | **總線發送佇列深度**<br/>(`bus_tx_queue_depth`) | <= 16 frames | **> 64 frames**<br/>(總線發送阻塞) | 丟棄歷史非關鍵微步指令 (Drop Stale Frames)，僅保留最新力矩設定點。 | 指令背壓截斷 |
| **Phase 2: Staging**<br/>指令共享記憶體 | **HAL 控制顯存/記憶體**<br/>(`hal_shm_allocated_mb`) | <= 32 MB | **> 64 MB**<br/>(顯存溢出) | 凍結高頻軌跡特徵鏡像，強制切換至純純量陣列指針模式。 | 停用高級軌跡緩衝 |
| **Phase 3: Compute**<br/>實時伺服閉環 | **關節負載力矩**<br/>(`joint_applied_torque_nm`) | <= 60.0 Nm | **> 85.0 Nm**<br/>(碰撞或過載) | 判定實體碰撞衝擊，觸發 ASIL-D 硬體急停 (E-STOP)，下發電子剎車將力矩歸零。 | 關節急停抱閘鎖定 |
| **Phase 4: Governance**<br/>安全熔斷與 ZDR | **硬急停指令覆寫確認**<br/>(`emergency_stop_triggered`) | False (正常運轉) | **True**<br/>(急停熔斷動作) | 執行 ZDR 雙重覆寫（0xAA -> 0x00）徹底抹除控制佇列，生成事故 Merkle 審計日誌。 | 系統物理切離鎖定 |
