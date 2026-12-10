# PHANToM Grid 技術白皮書：車規級故障安全與緊急治理引擎 (PG-MOD-18-FAILSAFE)

**模組代號**：PG-MOD-18-FAILSAFE  
**抽屜路徑**：04_功能模組庫_Level2_Modules/fail_safe_governance/  
**上游依賴**：edge_adaptive_controller (SPEC_12), autonomous_healer (SPEC_17), canfd_protocol_engine (SPEC_14)  
**下游介面**：實體 E-STOP 緊急剎車硬繼電器 (<10ms), 高壓母線接觸器 (HV Pyrofuse), WORM 審計庫  
**規範版本**：v2.6.0-phantom-titan  
**車規等級**：ISO 26262 ASIL-D (FTTI <= 10ms) / IEC 61508 SIL 3 / AUTOSAR Safety  
**法定落款**：[ RATIFIED & CO-SIGNED BY: 🎖️ COMMANDER JACK HU ✕ 👩‍💼 EXECUTIVE SECRETARY XIAOMI ]  

---

### 📁 模組實體檔案結構樹狀圖

```text
PHANTOM_GRID_Vehicle_Interface\
├── 01_頂層總綱與架構_Specs\
│   └── SPEC_18_Fail_Safe_Governance.md              # [本檔案] ASIL-D 故障安全治理四圖一表技術白皮書
├── 04_功能模組庫_Level2_Modules\
│   └── fail_safe_governance\
│       ├── __init__.py                              # 模組對外導出介面
│       ├── failsafe_spec.py                         # Level 2 軌道 B: 故障安全契約、ASIL-D 等級與 FTTI 限制
│       ├── failsafe_runner.py                       # Level 2 軌道 A: 五階段狀態機、看門狗餵狗與 E-STOP 物理硬鎖
│       ├── test_closure.py                          # Step 2: 三大閉環單元測試 (FTTI <= 10ms, ZDR=0.00MB)
│       └── run_test_task.py                         # Step 3: 任務級黑盒驗收 (標稱壓測/看門狗超時/1,500次混沌)
└── 07_混沌門禁驗收_Level5_Tests\
    └── test_hil_canfd_fiu_e2e.py                    # Level 5: 實車 HIL 端到端硬實時安全閉環門禁
```

---

### 圖一：系統總體架構與拓撲圖 (System Topology)

```mermaid
graph TD
    subgraph Vehicle_Domain_Inputs["[車載多源故障感知與通訊匯流]"]
        CAN_Fault["⚡ CAN-FD 總線差分短路 / Bus-Off (SPEC_14)"]
        Thermal_Fault["🔥 牽引馬達 / 電芯熱失控熔斷 (SPEC_17)"]
        Watchdog_Pulse["🐕 獨立雙核鎖步看門狗脈衝 (20ms Heartbeat)"]
    end

    subgraph FailSafe_Governance_Core["[ASIL-D 故障安全治理中樞 (FailSafeGovernanceRunner)]"]
        IngressFilter["📥 故障邊界過濾與優先級佇列 (Fault Arbiter)"]
        StateEngine["⚙️ 五階段 ASIL-D 零腦裂狀態機 (Safe State Engine)"]
        WatchdogGuard["⏱️ 硬體看門狗監督器 (FTTI <= 10ms Clock)"]
        ZDRScrubber["🧹 ZDR 物理雙重覆寫器 (0xAA -> 0x00, 0.00MB)"]
    end

    subgraph Hardware_Actuation_Layer["[物理層硬體執行與隔離保護]"]
        ESTOP_Relay["🚨 物理 E-STOP 硬繼電器 (斷電抱閘 <5ms)"]
        HV_Contactor["⚡ 高壓高爆熔絲 / 接觸器 (Pyrofuse Disconnect)"]
        Chassis_Brake["🦾 冗餘液壓機械制動器 (Mechanical Spring Brake)"]
    end

    subgraph Audit_Telemetry_Plane["[密碼學取證與戰情大盤]"]
        WORM_DB["🔐 WORM 審計資料庫 (failsafe_audit.db)"]
        TUI_Console["🖥️ 終端 TUI 戰情大盤 (SPEC_16)"]
    end

    CAN_Fault --> IngressFilter
    Thermal_Fault --> IngressFilter
    Watchdog_Pulse --> WatchdogGuard
    WatchdogGuard --> StateEngine
    IngressFilter --> StateEngine
    StateEngine -->|緊急硬鎖 E-STOP| ESTOP_Relay
    StateEngine -->|切斷高壓母線| HV_Contactor
    ESTOP_Relay --> Chassis_Brake
    StateEngine --> ZDRScrubber
    StateEngine -->|SHA-256 密碼學存證| WORM_DB
    StateEngine -->|即時狀態廣播| TUI_Console
```

---

### 圖二：全生命週期時序圖 (End-to-End Lifecycle Sequence)

```mermaid
sequenceDiagram
    autonumber
    participant SENSOR as ⚡ 故障感知來源
    participant FS as 🚨 故障安全治理中樞
    participant WDG as ⏱️ 硬體看門狗
    participant RELAY as 🚨 物理 E-STOP 繼電器
    participant ACT as 🦾 機械安全抱閘
    participant WORM as 🔐 密碼學審計庫

    Note over SENSOR,WORM: [階段 1：標稱健康巡檢 (Nominal Monitoring)]
    WDG->>FS: 20ms 週期餵狗心跳 (Heartbeat Tick)
    FS->>FS: 狀態機保持 NOMINAL_MONITORING (FTTI 延遲 <= 0.1ms)
    
    Note over SENSOR,WORM: [階段 2：致命故障注入突發 (Thermal / CAN-FD Meltdown)]
    SENSOR->>FS: 廣播 CRITICAL_FAULT 異常信號
    FS->>FS: 觸發安全仲裁，狀態遷移至 EMERGENCY_LOCKOUT (耗時 <= 2ms)
    
    Note over SENSOR,WORM: [階段 3：硬體物理熔斷處置 (FTTI <= 10ms 鐵律)]
    par 物理硬斷電
        FS->>RELAY: 強制切斷繼電器使能信號 (<5ms)
        RELAY->>ACT: 彈簧液壓釋放，啟動物理全抱閘
    and 記憶體物理覆寫
        FS->>FS: 啟動 ZDR 治理 (雙重覆寫 0xAA -> 0x00)
    end

    Note over SENSOR,WORM: [階段 4：密碼學存證與不可逆硬鎖]
    FS->>WORM: 固化災難日誌 + SHA-256 簽章 (不可逆硬鎖定)
    FS-->>SENSOR: 拒絕任何軟體復位指令，必須由統帥物理冷啟動
```

---

### 圖三：動態數值與五階段狀態機圖 (State Dynamics & ASIL-D FSM)

```mermaid
stateDiagram-v2
    [*] --> FS_INIT: 模組冷啟動 / 預分配安全緩衝區

    FS_INIT --> NOMINAL_MONITORING: 自檢通過 (POST All Clear) / 看門狗使能
    state NOMINAL_MONITORING {
        [*] --> CyclicHeartbeat
        CyclicHeartbeat: 每 20ms 定時餵狗 / 監控 FTTI 視窗
        CyclicHeartbeat: 繼電器閉合 (RELAY_CLOSED) / 允許全功率驅動
    }

    NOMINAL_MONITORING --> FAULT_DETECTED: 捕獲單點異常 (CRC 錯 / 電壓輕微抖動)
    state FAULT_DETECTED {
        [*] --> EvaluateSeverity
        EvaluateSeverity: 啟動 10ms 仲裁視窗 (FTTI Window)
        EvaluateSeverity: 過濾瞬態毛刺雜訊
    }

    FAULT_DETECTED --> NOMINAL_MONITORING: 毛刺消除 / 異常未持續 (>3 週期恢復)
    FAULT_DETECTED --> DEGRADED_SAFE_STATE: 非致命故障 (降額運行 / 限速 40km/h)
    state DEGRADED_SAFE_STATE {
        [*] --> LimpHolder
        LimpHolder: 限制車載電機輸出 <= 30%
        LimpHolder: 保持基礎轉向助力與雙閃警示
    }

    FAULT_DETECTED --> EMERGENCY_LOCKOUT: 致命故障 (短路 / 熱失控 / 看門狗逾時)
    DEGRADED_SAFE_STATE --> EMERGENCY_LOCKOUT: 降額過程中故障惡化
    state EMERGENCY_LOCKOUT {
        [*] --> HardwareTripped
        HardwareTripped: 物理繼電器立即切斷 (RELAY_OPEN)
        HardwareTripped: 扭矩輸出 0% / 執行 ZDR 物理銷毀
        HardwareTripped: 不可逆硬鎖定，拒絕任何軟體重啟
    }

    EMERGENCY_LOCKOUT --> [*]: 實車高壓下電安全休眠
```

---

### 圖四：故障注入防禦與極限環時空邊界圖 (Fault Defense & Boundary Phase)

```mermaid
graph LR
    subgraph Chaos_Attack_Vectors["[極端故障注入與攻擊矩陣 (FIU)]"]
        AttackA["⚡ 看門狗通訊中斷 (>50ms 無心跳)"]
        AttackB["⚡ CAN-FD / SOME/IP 總線物理短路"]
        AttackC["⚡ 記憶體緩衝區溢出與非法覆寫攻擊"]
        AttackD["⚡ 軟體非法嘗試解除 EMERGENCY_LOCKOUT"]
    end

    subgraph FailSafe_Shield["[ASIL-D 硬性防禦機制 (SPEC_18)]"]
        ShieldA["🛡️ 硬體定時中斷強制熔斷 (FTTI <= 10ms)"]
        ShieldB["🛡️ 雙軌獨立互鎖線路，瞬時切斷 RELAY"]
        ShieldC["🛡️ 預分配固定長度記憶體 + ZDR 雙重覆寫"]
        ShieldD["🛡️ 狀態機不可逆單向遷移保護閘"]
    end

    subgraph Deterministic_Safe_State["[終端確定性安全狀態 (Safe State)]"]
        StateA["✅ 系統自動跌入硬體斷電抱閘"]
        StateB["✅ 車輛安全抱死，防止失控溜車"]
        StateC["✅ 記憶體殘留 0.00MB，杜絕殘存洩漏"]
        StateD["✅ 鎖死狀態維持，僅允許最高統帥冷啟動"]
    end

    AttackA --> ShieldA --> StateA
    AttackB --> ShieldB --> StateB
    AttackC --> ShieldC --> StateC
    AttackD --> ShieldD --> StateD
```

---

### 表一：車規級防禦矩陣與硬性約束表 (Vehicle Armor Matrix)

| 檢驗項目 | 車規法規標準 | 實測指標 / 閥值硬約束 | 實作防禦機制與熔斷處置 | 測試驗收規範 |
| :--- | :--- | :--- | :--- | :--- |
| **故障容錯時間 (FTTI)** | ISO 26262 ASIL-D | 故障檢測至輸出指令 <= 10.0ms | 微秒級硬體中斷與狀態機原子遷移 | `test_closure.py` (Test 1) |
| **看門狗防咬死** | AUTOSAR Watchdog | 週期 20ms，逾時 > 50ms 熔斷 | 獨立倒計時定時器，逾時自動觸發急停 | `test_closure.py` (Test 2) |
| **繼電器物理斷電** | E-STOP Hardware | 斷電釋放時延 <= 5.0ms | 物理繼電器斷開使能，液壓彈簧機械抱死 | `test_closure.py` (Test 3) |
| **單向不可逆硬鎖** | ASIL-D Safety Lock | 軟體復位嘗試一律拒絕 (Reject) | 鎖定標記置位，僅實體斷電冷啟動復位 | `test_closure.py` (Test 4) |
| **記憶體殘留物理置零**| ZDR 雙重覆寫規範 | 銷毀後記憶體殘留必須 == 0.00 MB | 0xAA 緊隨 0x00 物理覆寫，執行主動 GC | `test_closure.py` (Test 5) |
| **密碼學取證防篡改** | ISO/SAE 21434 WORM | 100% 條目具有 SHA-256 簽章 | 寫入 SQLite 審計表，保證司法級採信 | `run_test_task.py` (Task 1) |
| **混沌極限壓力吞吐** | 1,500 次混沌門禁 | 1,500 次連續注入零崩潰、零腦裂 | 零動態分配，預設環形緩衝區與原子互鎖 | `run_test_task.py` (Task 2) |
