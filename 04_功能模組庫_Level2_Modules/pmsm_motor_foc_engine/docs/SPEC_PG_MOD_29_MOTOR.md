# PHANToM Grid :: Specification for PG-MOD-29-MOTOR
> **Module ID**: `PG-MOD-29-MOTOR`  
> **Module Name**: Automotive PMSM Servo Motor FOC Vector Control & Dynamic Thermal Damping Engine  
> **Supreme Sovereign**: Jack Hu (Solo Architect)  
> **Version**: `v1.0.0-SOVEREIGN-FOC`

---

## 1. Executive Overview
`PG-MOD-29-MOTOR` provides ASIL-D certified Field-Oriented Control (FOC), Clarke/Park coordinate transformations, and Space Vector PWM (SVPWM) modulation for automotive-grade permanent magnet synchronous motors (PMSM). When target torque exceeds 85.0 Nm or thermal overload is triggered, the engine injects 1.35x rigid damping and activates ASIL-D safe-state suppression, followed by 2-Pass ZDR memory zeroing (0.00MB residual).

---

## 2. Four Diagrams & One Table

### 2.1 System Topology (`diagrams/01_system_topology.mmd`)
```mermaid
graph TD
    Sovereign([最高統帥 Jack Hu / Solo HITL]) -->|Target Torque & Speed Contract| IngressGate[Phase 1: Ingress Torque & ASIL-D Voltage Validation]
    
    subgraph MOTOR_FOC_ENGINE [PG-MOD-29-MOTOR Core Pipeline]
        IngressGate --> ClarkParkTransform[Phase 2: Clark / Park Transform & d-q Decoupling <= 1.85us]
        ClarkParkTransform --> SVPWMKernel[Phase 3: Space Vector PWM & Thermal Model Observer]
        
        SVPWMKernel --> GuardCheck{Over-Current & Thermal Meltdown Guard}
        GuardCheck -->|Nominal (Torque <= 85Nm / Temp <= 105C)| OutputSink[Phase 4: PWM Gate Inverter Output & WORM Audit]
        GuardCheck -->|Over-Torque > 85Nm / Over-Temp| ThermalDamp[Trigger 1.35x Torque Damping & ASIL-D E-STOP]
    end

    ThermalDamp --> ZeroMemory[2-Pass ZDR Memory Purge & 0.00MB Residual]
    ZeroMemory --> WORM_Log[WORM Cryptographic Receipt]
```

### 2.2 Lifecycle Sequence (`diagrams/02_lifecycle_sequence.mmd`)
```mermaid
sequenceDiagram
    autonumber
    participant Sovereign as 最高統帥 (Brain)
    participant Core as FOC 向量計算核心 (Muscle)
    participant Sensor as 編碼器與相電流探針 (Sensor)
    participant Inverter as 三相逆變器 (Hardware)
    participant WORM as WORM 審計保險庫

    Sovereign->>Core: 注入目標轉矩與轉速指令
    Sensor->>Core: 回傳 Ia, Ib 相電流與電角度 (延遲 <= 1.85us)
    Core->>Core: 執行 Clark / Park 坐標變換與 PI 閉環
    Core->>Inverter: 發送 SVPWM 三相佔空比信號
    Inverter-->>Core: 回報溫升數據 (82°C <= 105°C)
    Core->>WORM: 簽署 2-Pass 清毀保證與 WORM-MOTOR-FOC 收執
```

### 2.3 State Transitions (`diagrams/03_state_transition.mmd`)
```mermaid
stateDiagram-v2
    [*] --> FOC_BOOT : 初始化相電流 ADC 與編碼器原點
    FOC_BOOT --> ANGLE_LOCKED : 電氣角鎖定，時鐘抖動 <= 50us
    
    state ANGLE_LOCKED {
        [*] --> Current_Loop
        Current_Loop --> Thermal_Check : 監測 IGBT 與電機溫升
        Thermal_Check --> Current_Loop : 溫度正常 (<= 85C)
        Thermal_Check --> Damping_Trip : 扭矩 > 85Nm 或過溫，觸發 1.35x 剛性阻尼
    }

    ANGLE_LOCKED --> ZDR_SEALED : 任務終止或硬體 E-STOP
    ZDR_SEALED --> [*] : 2-Pass 實體抹除完畢 (0.00MB 殘留)
```

### 2.4 Safety Boundaries (`diagrams/04_safety_boundaries.mmd`)
```mermaid
graph LR
    TorqueDemand[轉矩與相電流請求] --> LimitCheck{Torque <= 85Nm & Current <= 150A?}
    LimitCheck -->|安全| RunFOC[執行 SVPWM 高頻變換 (20kHz)]
    LimitCheck -->|超限| TriggerESTOP[觸發 ASIL-D 全域硬體 E-STOP]
    
    RunFOC --> TempCheck{IGBT 溫度 <= 105°C?}
    TempCheck -->|正常| DriveMotor[驅動三相電機輸出]
    TempCheck -->|過溫| ApplyDamping[注入 1.35x 轉矩衰減阻尼]
    ApplyDamping --> DriveMotor

    TriggerESTOP --> WIPE[2-Pass ZDR 實體清零 (0.00MB 殘留)]
    WIPE --> SignReceipt[簽發 WORM-MOTOR 審計防偽標籤]
```

### 2.5 Defense Matrix (`docs/TABLE_01_DEFENSE_MATRIX.md`)
| 執行階段 (Phase) | 核心算子與模組 (Module / Kernel) | 資源與參數配置 (Resource Spec) | 致命失分/故障模式 (Anti-Pattern) | 門禁守衛與防禦標準 (Hard Gate) | 阻尼與修正策略 (Damping & Recovery) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress** | Phase Current & Torque Parser | 20kHz 採樣率，時間預算 $\le 1.85\,\mu\text{s}$ | 相序接反、電流傳感器失靈、ADC 溢位 | 數據完整性 $100\%$，無非數（NaN） | 自動停機並鎖死上橋臂 PWM |
| **Phase 2: Staging** | Clark / Park Transform Arena | 浮點 SIMD 向量運算，電角度對齊 | 坐標變換奇點、角度反向跳變 | 坐標變換計算延遲 $\le 1.85\,\mu\text{s}$ | 啟動上一週期卡爾曼濾波外推補償 |
| **Phase 3: Compute** | SVPWM & Thermal Damping Kernel | 三相逆變調變，熱模型觀測器 | 轉矩過載（$>85\,\text{Nm}$）、IGBT 燒毀 | 轉矩過載即刻切換 1.35x 剛性阻尼 | 強制將輸出電流限制至額定值 60% |
| **Phase 4: Governance**| 2-Pass ZDR Memory Purge | 雙重位元（`0xAA` $\to$ `0x00`）實體覆寫 | 暫存轉矩殘留、電機未置入 Safe-State | 敏感殘留量嚴格 $= 0.00\,\text{MB}$，WORM 簽章 | 執行物理清零並斷開主繼電器 |

---

## 3. Four Hard Verification Gates
1. **Gate 1**: Nominal FOC coordinate transform and compute latency $\le 50.0\mu\text{s}$ (Nominal sub-ms).
2. **Gate 2**: ASIL-D Overload Guard (Torque $> 85.0\text{Nm}$ suppressed effectively).
3. **Gate 3**: 1.35x rigid damping jump verified under high load.
4. **Gate 4**: 2-Pass ZDR physical memory overwrite (0.00MB residual) and cryptographic `WORM-MOTOR-` receipt.
