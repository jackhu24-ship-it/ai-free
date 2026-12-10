# PHANToM Grid 技術白皮書：車載邊緣自主自癒與動態降額引擎 (PG-MOD-17-HEAL)

**模組代號**：PG-MOD-17-HEAL  
**抽屜路徑**：04_功能模組庫_Level2_Modules/autonomous_healer/  
**上游依賴**：SOME/IP SOA 網關 (0x8001 / 0x8002), 數位孿生鏡像引擎 (SPEC_02 / SPEC_14)  
**下游介面**：VCU 功率限額控制器, ASIL-D 故障安全治理單元 (SPEC_18), WORM 密碼學審計庫  
**規範版本**：v2.6.0-phantom-titan  
**車規等級**：ISO 26262 ASIL-D / AUTOSAR Adaptive / Cyber-Physical Closed-Loop Healing  
**法定落款**：[ RATIFIED & CO-SIGNED BY: 🎖️ COMMANDER JACK HU ✕ 👩‍💼 EXECUTIVE SECRETARY XIAOMI ]  

---

### 📁 模組實體檔案結構樹狀圖

```text
PHANTOM_GRID_Vehicle_Interface\
├── 01_頂層總綱與架構_Specs\
│   └── SPEC_17_Autonomous_Healer.md                 # [本檔案] L3 自主修復引擎四圖一表技術白皮書
├── 04_功能模組庫_Level2_Modules\
│   └── autonomous_healer\
│       ├── __init__.py                              # 模組對外導出介面
│       ├── autonomous_healer.py                     # 核心實作：4級動態降額、SOME/IP訂閱、遲滯自癒與WORM審計
│       ├── test_healer_closure.py                   # Step 2: 單元閉環測試 (覆蓋率>=78%, ZDR=0.00MB)
│       └── run_test_task.py                         # Step 3: 任務級黑盒驗收 (過溫/欠壓/跛行/停機/遲滯/雙簽)
└── 07_混沌門禁驗收_Level5_Tests\
    └── test_hil_canfd_fiu_e2e.py                    # Level 5: 實車 HIL 端到端硬實時自癒門禁
```

---

### 圖一：系統總體架構與拓撲圖 (System Topology)

```mermaid
graph TD
    subgraph Vehicle_Sensors_Actuators["[車載物理執行器與感測層]"]
        MotorDrive["⚡ 主驅牽引電機 (Inverter/Motor)"]
        HV_Battery["🔋 高壓動力電池組 (High-Voltage Battery)"]
        ThermalSensors["🌡️ 溫度/電壓感測器節點 (Temp/Volt Transducers)"]
    end

    subgraph RealTime_Communication_Fabric["[車載高速以太網與 SOA 網關 (SOME/IP)]"]
        SOAGateway["🌐 SOA 網關服務器 (SOAGatewayTwin)"]
        Event8001["📡 Event 0x8001: 執行器狀態廣播"]
        Event8002["📡 Event 0x8002: 感測遙測資料 (電壓/溫度)"]
    end

    subgraph Autonomous_Healing_Core["[L3 邊緣自主修復中樞 (AutonomousHealer)]"]
        SubCallback["📥 Zero-Copy HPC 回調與 UDP 30490 監聽器"]
        DecisionCore["🧠 四級階梯自律降額推演引擎 (Derating Decision FSM)"]
        HysteresisCtrl["🔄 遲滯回差保護器 (Thermal/Voltage Hysteresis)"]
        TwinSync["🪞 數位孿生雙向熱同步 (DigitalTwinMirrorEngine)"]
    end

    subgraph Safety_Governance_Audit["[ASIL-D 安全治理與 WORM 密碼學審計庫]"]
        FailSafeUnit["🚨 故障安全治理單元 (SPEC_18 FailSafe)"]
        SQLiteWORM["🔐 密碼學 WORM 審計日誌庫 (healing_audit.db)"]
        SHA256Sign["✍️ SHA-256 防篡改流水號雙簽印章"]
    end

    ThermalSensors -->|實體採樣| RealTime_Communication_Fabric
    SOAGateway --> Event8001
    SOAGateway --> Event8002
    Event8001 --> SubCallback
    Event8002 --> SubCallback
    SubCallback --> DecisionCore
    DecisionCore <--> HysteresisCtrl
    DecisionCore -->|動態更新狀態與功率上限| TwinSync
    TwinSync -->|扭矩鉗位指令 <=10ms| MotorDrive
    DecisionCore -->|緊急斷電觸發| FailSafeUnit
    DecisionCore -->|全量自癒事件紀錄| SQLiteWORM
    SQLiteWORM --> SHA256Sign
```

---

### 圖二：全生命週期時序圖 (End-to-End Lifecycle Sequence)

```mermaid
sequenceDiagram
    autonumber
    participant GW as 🌐 SOME/IP 網關
    participant HEAL as 🧠 自主修復引擎 (Healer)
    participant TWIN as 🪞 數位孿生鏡像 (Twin)
    participant VCU as ⚡ 牽引馬達 VCU
    participant DB as 🔐 WORM 審計資料庫

    Note over GW,DB: [階段 1：正常巡航運行 (Level 0 Normal)]
    GW->>HEAL: 遙測推送 0x8002 (Temp=65°C, Volt=380V)
    HEAL->>HEAL: 評估指標：標稱範圍 (Level 0, 扭矩上限 100%)
    HEAL->>TWIN: 同步狀態 (safety_mode="NORMAL_OPERATION", degraded=False)
    
    Note over GW,DB: [階段 2：熱負荷上升觸發動態降額 (Level 1 Derating)]
    GW->>HEAL: 遙測推送 0x8002 (Temp=78°C, Volt=370V)
    HEAL->>HEAL: 檢測 Temp >= 75°C -> 觸發動態熱修剪 (Level 1)
    HEAL->>VCU: 鉗位扭矩上限至 70% (FTTI <= 10ms)
    HEAL->>TWIN: 標記 motor_degraded=True, safety_mode="DERATED_LEVEL_1"
    HEAL->>DB: 寫入審計條目 + SHA-256 數位簽章 (Action: THERMAL_TRIMMING)

    Note over GW,DB: [階段 3：極限高溫觸發跛行回家 (Level 2 Limp-Home)]
    GW->>HEAL: 遙測推送 0x8002 (Temp=88°C, Volt=360V)
    HEAL->>HEAL: 檢測 Temp >= 85°C -> 升級為跛行回家保護 (Level 2)
    HEAL->>VCU: 嚴格鉗位扭矩上限至 30%
    HEAL->>TWIN: safety_mode="LIMP_HOME"
    HEAL->>DB: 寫入審計條目 (Action: EMERGENCY_DERATING)

    Note over GW,DB: [階段 4：低溫冷卻遲滯自癒復歸 (Hysteresis Recovery)]
    GW->>HEAL: 遙測推送 0x8002 (Temp=58°C, Volt=375V)
    HEAL->>HEAL: 檢測 Temp < 60°C (低於滯後門檻 70°C) -> 執行自癒復歸
    HEAL->>VCU: 平滑恢復扭矩上限至 100%
    HEAL->>TWIN: safety_mode="NORMAL_OPERATION", degraded=False
    HEAL->>DB: 寫入自癒復歸審計紀錄 (Action: AUTO_RECOVERY, SHA-256 固化)
```

---

### 圖三：動態數值與階梯降額狀態圖 (State Dynamics & Derating FSM)

```mermaid
stateDiagram-v2
    [*] --> LEVEL_0_NORMAL: 系統冷開機 / 100% 標稱功率

    state LEVEL_0_NORMAL {
        [*] --> NominalMonitoring
        NominalMonitoring: Temp <= 75°C 且 Volt >= 350V
        NominalMonitoring: 扭矩輸出 100% / motor_degraded=False
    }

    LEVEL_0_NORMAL --> LEVEL_1_DYNAMIC_DERATING: 75°C < Temp <= 85°C 或 320V <= Volt < 350V
    state LEVEL_1_DYNAMIC_DERATING {
        [*] --> ThermalTrimming
        ThermalTrimming: 扭矩輸出鉗位至 70%
        ThermalTrimming: 啟動冷卻泵最大散熱 / WORM 審計流水日誌
    }

    LEVEL_1_DYNAMIC_DERATING --> LEVEL_2_LIMP_HOME: 85°C < Temp <= 105°C 或 Volt < 320V
    state LEVEL_2_LIMP_HOME {
        [*] --> LimpHomeProtection
        LimpHomeProtection: 扭矩輸出鉗位至 30%
        LimpHomeProtection: 關閉非關鍵舒適負載 / 警示燈閃爍
    }

    LEVEL_2_LIMP_HOME --> LEVEL_3_EMERGENCY_STOP: Temp > 105°C 或 極限過溫欠壓並發
    state LEVEL_3_EMERGENCY_STOP {
        [*] --> HardwareMeltdownLockout
        HardwareMeltdownLockout: 扭矩輸出強制為 0%
        HardwareMeltdownLockout: 通知 SPEC_18 斷開安全繼電器 (<10ms)
    }

    LEVEL_3_EMERGENCY_STOP --> [*]: 物理斷電停機 (Manual Reset Required)

    LEVEL_2_LIMP_HOME --> LEVEL_1_DYNAMIC_DERATING: Temp < 80°C 且 Volt >= 330V
    LEVEL_1_DYNAMIC_DERATING --> LEVEL_0_NORMAL: 遲滯回歸 Temp < 60°C~70°C 且 Volt >= 360V
```

---

### 圖四：故障注入防禦與極限環時空邊界圖 (Fault Defense & Boundary Phase)

```mermaid
graph LR
    subgraph Cyber_Physical_Attacks["[故障注入與極端物理場景 (FIU)]"]
        Attack1["⚡ 熱失控急遽升溫 (dT/dt > 5°C/s)"]
        Attack2["⚡ 電芯瞬斷欠壓突跌 (Volt < 300V)"]
        Attack3["⚡ SOME/IP 封包撕裂或長度不足 (<16B)"]
        Attack4["⚡ 偽造/竄改審計日誌攻擊"]
    end

    subgraph Protective_Shield["[自適應裝甲防護盾 (SPEC_17 Healer)]"]
        Shield1["🛡️ 奈秒級溫度梯度外推與多卡雙流鉗位"]
        Shield2["🛡️ 欠壓瞬時硬保護 (直接拉降至 Level 2)"]
        Shield3["🛡️ 嚴格 struct.unpack 邊界校驗與靜默丟棄"]
        Shield4["🛡️ SHA-256 密碼學逐筆雜湊鍊條驗證"]
    end

    subgraph Safe_State_Actuation["[ISO 26262 ASIL-D 安全歸宿 (Safe State)]"]
        Safe1["✅ 扭矩平滑遞減 (無衝擊顛簸)"]
        Safe2["✅ Limp-Home 跛行入庫確保人身安全"]
        Safe3["✅ 零異常擴散 / ZDR 覆寫 0.00MB 殘留"]
        Safe4["✅ 完整防篡改取證鏈 (Court-Admissible Evidence)"]
    end

    Attack1 --> Shield1 --> Safe1
    Attack2 --> Shield2 --> Safe2
    Attack3 --> Shield3 --> Safe3
    Attack4 --> Shield4 --> Safe4
```

---

### 表一：車規級防禦矩陣與硬性約束表 (Vehicle Armor Matrix)

| 檢驗項目 | 車規法規標準 | 實測指標 / 閥值硬約束 | 實作防禦機制與熔斷處置 | 測試驗收規範 |
| :--- | :--- | :--- | :--- | :--- |
| **一級動態熱降額** | ISO 26262 Part 4 | 電機溫度 > 75.0°C | 扭矩上限鉗位至 70%，觸發冷卻增強 | `test_healer_closure.py` (Test 1) |
| **二級跛行回家** | ISO 26262 ASIL-D | 溫度 > 85.0°C 或 電壓 < 320V | 扭矩上限鉗位至 30%，維持轉向助力 | `test_healer_closure.py` (Test 2) |
| **三級緊急停機** | E-STOP Safety Relay | 溫度 > 105.0°C | 扭矩強制清零 0%，切斷高壓繼電器 | `test_healer_closure.py` (Test 3) |
| **遲滯回差防抖動** | IEC 61508 Hysteresis | 降額恢復冷卻門檻 < 60°C~70°C | 避免邊界反覆跳動震盪，平滑恢復 100% | `test_healer_closure.py` (Test 4) |
| **通訊容錯防破包** | AUTOSAR SOME/IP | Header < 16B 或 Payload < 5B | 邊界長度驗證、非法封包靜默隔離 | `test_healer_closure.py` (Test 5) |
| **密碼學審計完整性** | ISO/SAE 21434 WORM | 100% 具備 SHA-256 雜湊簽章 | 寫入 SQLite `healing_audit_log` 防篡改 | `run_test_task.py` (Task 1) |
| **記憶體殘留治理** | ASIL-D ZDR 物理置零 | 壓力退出後殘留必須 == 0.00 MB | 執行 GC 與緩衝區清空，杜絕顯存洩漏 | `run_test_task.py` (Task 2) |
