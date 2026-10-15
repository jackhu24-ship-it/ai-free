# PHANToM Grid 技術白皮書：邊緣自適應控制器與奇異值阻尼 HAL (PG-MOD-12-HAL)

**模組代號**：PG-MOD-12-HAL
**架構階層**：04_功能模組庫_Level2_Modules/edge_adaptive_controller/
**上游依賴**：dynamic_physics_critic (SPEC_04), edge_perception_stream (SPEC_06), nexus_master_brain (SPEC_13)
**下游介面**：vehicle_interface_hil (SPEC_14), embodied_actuator_hardware
**規範版本**：v2.6.0-phantom-titan
**安全等級**：ISO 26262 ASIL-D 奇異值動態阻尼抑制 / 硬即時控制週期 <= 1.0ms / ZDR 0.00MB
**法定落款**：[ RATIFIED & CO-SIGNED BY: 🎖️ COMMANDER JACK HU ✕ 👩‍💼 EXECUTIVE SECRETARY XIAOMI ]

---

### 📁 模組實體檔案結構樹狀圖 (方案 A: 架構抽屜宣告)

```text
PHANTOM_GRID_Aria_Titan\
├── 01_頂層總綱與架構_Specs\
│   └── SPEC_12_Edge_Adaptive_Controller.md      # [本檔案] 邊緣自適應控制器四圖一表白皮書
├── 02_基底元素庫_Level0_Elements\
│   └── hal_actuator_ring_buffer.py              # Level 0: 零拷貝底盤關節控制指令緩衝環
├── 03_原子小配件_Level1_Parts\
│   └── jacobian_svd_damper.py                   # Level 1: 雅可比矩陣奇異值分解 (SVD) 阻尼調節器
├── 04_功能模組庫_Level2_Modules\
│   └── edge_adaptive_controller\
│       ├── __init__.py                          # 模組對外介面宣告
│       ├── hal_spec.py                          # Level 2 軌道 B: HAL 抽象契約、扭矩常數與安全閥值
│       ├── hal_runner.py                        # Level 2 軌道 A: 四階段狀態機與 1.35x 奇異剛性阻尼
│       └── test_closure.py                      # Level 2: 三大工程閉環單元測試
└── 07_混沌門禁驗收_Level5_Tests\
    └── test_hal_adaptive_e2e_isolation.py       # Level 5: 雙場景 1,500 次關節卡死與突波注入壓測

```

### 圖一：系統總體架構與拓撲圖 (graph TD)

```mermaid
   graph TD
    BrainControl["🧠 泰坦大腦運動規劃指令 (SPEC_13)"] --> IngressGate["⚡ Phase 1: 控制指令入口閘門 (週期 <= 1.0ms)"]
    
    subgraph VRAMGuard["Global VRAMGuard Ceiling (50.0 GiB)"]
        IngressGate --> HalBuffer["🧪 Level 0: 零拷貝控制指令環 (hal_actuator_ring_buffer.py)"]
        IngressGate -->|"> 50GB Alert"| HardBreaker["Hard Circuit Breaker 硬熔斷保護"]
    end

    subgraph HalCore["PG-MOD-12 雙軌控制引擎 (Level 2)"]
        HalBuffer --> SpecB["📜 軌道 B: HAL 控制契約規格 (hal_spec.py)"]
        SpecB --> RunnerA["⚙️ 軌道 A: 四階段狀態機 (hal_runner.py)"]
        RunnerA --> SvDCore["📐 雅可比 SVD 奇異值動態阻尼濾波器 (jacobian_svd_damper.py)"]
    end

    SvDCore -->|"條件數 sigma <= 10.0"| ActuatorOut["🦾 車載/具身執行機構 (Torque Normal <= 85Nm)"]
    SvDCore -->|"奇異突波 10.0 < sigma <= 25.0"| DampedSafe["🛡️ 觸發 1.35x 剛性運動平滑衰減"]
    SvDCore -->|"關節卡死或扭矩 > 90Nm 連續 3 幀"| ESTOP["🚨 觸發 HAL_LOCKDOWN 硬體緊急煞停 (E-STOP)"]

    ActuatorOut --> Governance["Phase 4: ZDR 物理銷毀 (0.00MB) & WORM SHA-256 存證"]
    DampedSafe --> Governance
    ESTOP --> SafeHalt["ASIL-D 原地抱閘安全停車態"]

```

### 圖二：全生命週期時序互動流向圖 (sequenceDiagram)

```mermaid
   sequenceDiagram
    autonumber
    actor Brain as 🧠 泰坦中樞運動規劃
    participant Ingress as ⚡ 控制指令輸入門禁
    participant Runner as ⚙️ HAL 控制狀態機 (Runner A)
    participant SVD as 📐 雅可比 SVD 濾波器 (Level 1)
    participant Chassis as 🚗 實車底盤 / 具身關節
    participant ZDR as 🔒 ZDR 物理銷毀引擎

    Brain->>Ingress: 下發關節期望位置與角速度 (dt <= 1.0ms)
    Ingress->>Runner: 檢驗指令幀時效與 CRC64 校驗碼
    alt 延遲逾時 > 1.0ms 或數值含 NaN/Inf
        Runner->>Runner: 觸發逾時丟棄，沿用前一週期前饋保持
    else 數值合法且未超限
        Runner->>SVD: 計算雅可比矩陣奇異值條件數 sigma
        SVD-->>Runner: 返回奇異特徵指標 condition_sigma
        alt condition_sigma <= 10.0 (標稱平滑區間)
            Runner->>Runner: 標稱 1.0x 推進，計算正常控制扭矩
        else 10.0 < condition_sigma <= 25.0 (接近運動奇異點)
            Runner->>Runner: 躍遷 DAMPED_CONTROL，強制注入 1.35x 剛性阻尼抑制震盪
        else condition_sigma > 25.0 或扭矩超標 (連續 3 幀)
            Runner->>Runner: 觸發 HAL_LOCKDOWN 抱閘，下達 E-STOP 煞停
        end
        Runner->>Chassis: 零拷貝輸出底盤硬體控制幀 (Latency <= 0.05ms)
    end
    Runner->>ZDR: 觸發中介微元運算矩陣清零
    ZDR->>ZDR: 雙重覆寫 (0xAA -> 0x00) 原地置零
    ZDR-->>Runner: 確證殘留嚴格等於 0.000000 MB，簽發 PG-RECEIPT-12

```

### 圖三：ASIL-D 奇異值自適應狀態機躍遷圖 (stateDiagram-v2)   

```mermaid
   stateDiagram-v2
    [*] --> HAL_STANDBY: 控制器初始化 / 致動器通電自檢
    HAL_STANDBY --> COMMAND_INGRESS: 接收上層運動規劃指令 (dt <= 1.0ms)
    
    COMMAND_INGRESS --> KINEMATIC_SOLVE: 格式校驗通過且未含奇異值
    COMMAND_INGRESS --> HARDWARE_FAULT: 指令溢出 / 通訊逾時
    
    KINEMATIC_SOLVE --> NOMINAL_DRIVE: 條件數 sigma <= 10.0 (1.0x 標稱跟隨)
    KINEMATIC_SOLVE --> DAMPED_DRIVE: 奇異突波 10.0 < sigma <= 25.0 (1.35x 剛性阻尼)
    
    DAMPED_DRIVE --> NOMINAL_DRIVE: 幾何解算脫離奇異點平滑復原
    DAMPED_DRIVE --> HAL_LOCKDOWN: 連續 3 幀 sigma > 25.0 (抱閘鎖死)
    
    NOMINAL_DRIVE --> DISPATCH_OUTPUT: 指令送入 CAN-FD/SOMEIP 硬體總線
    DISPATCH_OUTPUT --> GOVERNANCE_ZDR: 輸出完成，移交治理
    GOVERNANCE_ZDR --> HAL_STANDBY: ZDR 物理銷毀 0.00MB，等待下一週期
    
    HAL_LOCKDOWN --> HAL_STANDBY: FTTI <= 50ms 原地復歸或切入安全停車 Safe-State

```

### 圖四：安全邊界、顯存熔斷與排版隔離防衛圖 (graph LR)

```mermaid
   graph LR
    subgraph VRAM_Ceiling["顯存天花板監控 (VRAMGuard)"]
        V1["軟告警線: <= 45.0 GiB (90%)<br/>清理底盤歷史軌跡快取"]
        V2["硬熔斷線: > 50.0 GiB (100%)<br/>拒絕高階軌跡規劃，退回基礎循跡"]
    end

    subgraph Actuator_Boundaries["運動控制物理邊界"]
        A1["最大關節扭矩: Torque <= 85.0 Nm"]
        A2["硬體控制週期: Loop <= 1.0 ms"]
        A3["奇異條件數: sigma <= 10.0 (臨界 25.0)"]
        A4["控制封包大小: Payload <= 64 KB"]
    end

    subgraph Protective_Actions["防禦處置動作"]
        P1["1.35x 剛性奇異阻尼自適應平滑"]
        P2["HAL_LOCKDOWN 抱閘與 E-STOP 急停"]
        P3["ZDR 雙重覆寫 (0xAA -> 0x00) 0.00MB 清毀"]
        P4["WORM 審計: SHA-256 收執簽章"]
    end

    Actuator_Boundaries --> Protective_Actions
    VRAM_Ceiling --> Protective_Actions

```

---

### 表一：系統資源調配、臨界邊界與防禦矩陣表

| 階段別 (Phase) | 核心監控指標與變數合約 | 標稱標準規格 (Nominal) | 臨界超標門檻 (Critical Limit) | 自動防禦處置動作 (Action) | Fallback 逃生路徑 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress**<br/>運動指令進港 | **指令傳輸延遲**<br/>(`command_latency_ms`) | <= 0.20 ms | **> 1.00 ms**<br/>(指令佇列阻塞滯後) | 丟棄逾時指令，沿用上一有效幀加速度前饋外推。 | 保持當前姿態減速運行 |
| **Phase 1: Ingress**<br/>指令數值檢驗 | **浮點數完整性**<br/>(`numerical_integrity`) | 有限數 (Finite) | **檢測出 NaN / Inf**<br/>(算法發散或指標踩踏) | 拋出 NumericalSingularityError，硬性阻斷輸出。 | 原地維持前一正常幀扭矩 |
| **Phase 2: Staging**<br/>顯存安全天花板 | **控制器顯存佔用**<br/>(`vram_peak_gb`) | <= 45.0 GiB | **> 50.0 GiB**<br/>(觸發顯存暴走硬牆) | 觸發看門狗熔斷，強制拒絕分配新緩衝區，執行緊縮垃圾回收。 | 降級為純本機單片機模式 |
| **Phase 3: Compute**<br/>奇異值動態阻尼 | **雅可比條件數**<br/>(`condition_sigma`) | sigma <= 10.0 | **10.0 < sigma <= 25.0**<br/>(機械手臂/底盤進入奇異區) | 啟動自適應剛性阻尼，施加 **1.35x 運動衰減** 縮小姿態突波。 | 平滑限速並繞開奇異軌跡 |
| **Phase 3: Compute**<br/>硬體抱閘緊急煞停 | **連續奇異值超標**<br/>(`sigma_breach_count`) | 連續超標 < 3 幀 | **sigma > 25.0 連續 3 幀**<br/>(關節卡死或機械共振) | 觸發 HAL_LOCKDOWN 抱閘鎖死，下發 ASIL-D E-STOP 緊急煞停。 | 切入硬體安全煞停 Safe-State |
| **Phase 4: Governance**<br/>記憶體物理銷毀 | **ZDR 指令緩衝殘留**<br/>(`zdr_residual_quota`) | 0.00 MB<br/>(`ref is None`) | **> 0.00 MB**<br/>(`ref is not None`) | 執行雙重覆寫 (0xAA -> 0x00) 原地置零，強制 gc.collect() 銷毀。 | 觸發硬性 Assert 阻斷進程 |
| **Phase 4: Governance**<br/>審計合法性驗證 | **WORM 存證簽章**<br/>(`sha256_audit_seal`) | SHA-256 雜湊有效 | 雜湊校驗不符 / 分叉 | 阻斷致動器發送，簽發 WORM 事故存證日誌，通報海關拒簽。 | 凍結控制並切入審計模式 |