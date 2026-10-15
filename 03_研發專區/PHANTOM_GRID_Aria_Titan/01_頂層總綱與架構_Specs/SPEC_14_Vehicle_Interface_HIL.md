# PHANToM Grid 技術白皮書：車規級實車介面與通訊引擎 (PG-MOD-14-HIL)

**模組代號**：PG-MOD-14-HIL  
**抽屜路徑**：06_實車介面與通訊_Level4_VehicleHIL/canfd_protocol_engine/  
**上游依賴**：edge_adaptive_controller (SPEC_12), nexus_master_brain (SPEC_13)  
**下游介面**：線控底盤執行器 (Drive-by-Wire Chassis Actuators), 物理安全繼電器 (E-STOP Relays)  
**規範版本**：v2.6.0-phantom-titan  
**車規等級**：ISO 26262 ASIL-D / ISO 11898-2 (CAN-FD) / IEEE 802.1AS (gPTP) / AUTOSAR SOME/IP  
**法定落款**：[ RATIFIED & CO-SIGNED BY: 🎖️ COMMANDER JACK HU ✕ 👩‍💼 EXECUTIVE SECRETARY XIAOMI ]  

---

### 📁 模組實體檔案結構樹狀圖

```text
PHANTOM_GRID_Aria_Titan\
├── 01_頂層總綱與架構_Specs\
│   └── SPEC_14_Vehicle_Interface_HIL.md            # [本檔案] 車規級實車介面四圖一表白皮書
├── 06_實車介面與通訊_Level4_VehicleHIL\
│   └── canfd_protocol_engine\
│       ├── __init__.py                              # 模組對外介面宣告
│       ├── canfd_spec.py                            # Level 4 軌道 B: CAN-FD 抽象契約、DLC 限制與狀態碼
│       ├── canfd_runner.py                          # Level 4 軌道 A: CAN-FD 四階段狀態機與 ASIL-D 短路熔斷
│       ├── someip_spec.py                           # Level 4 軌道 B: SOME/IP 協議契約與 Service ID 白名單
│       ├── someip_runner.py                         # Level 4 軌道 A: SOME/IP 雙軌運行器與 gPTP 時鐘阻尼
│       ├── test_canfd_closure.py                    # Level 4: 三大工程閉環單元測試
│       └── run_test_task.py                         # Level 4: 雙場景黑盒與 1,500 次混沌壓測
└── 07_混沌門禁驗收_Level5_Tests\
    └── test_hil_vehicle_e2e_isolation.py            # Level 5: 車規實車通訊端到端隔離門禁驗收
```

---

### 圖一：系統總體架構與拓撲圖 (System Topology)

```mermaid
graph TD
    subgraph Compute_Host["[算力主機層 (Thor / Orin)]"]
        Nexus_Brain["🧠 中央總裝大腦 (SPEC_13)"]
        HAL_Core["⚙️ 邊緣自適應 HAL (SPEC_12)"]
    end

    subgraph RealTime_Gateway["[車載即時通訊網關 (SOME/IP & gPTP)]"]
        SOMEIP_Node["🌐 SOME/IP 服務路由器 (someip_runner.py)"]
        GPTP_Sync["⏱️ IEEE 802.1AS 奈秒時鐘同步器"]
    end

    subgraph Safety_MCU["[車規雙核鎖步安全微控制器 (Safety MCU)]"]
        CANFD_Engine["🚗 CAN-FD 協議引擎 (canfd_runner.py)"]
        Watchdog["🐕 ASIL-D 獨立硬體看門狗 (20ms)"]
    end

    subgraph Physical_Chassis["[線控底盤與實車物理執行層]"]
        FIU["⚡ 物理故障注入單元 (FIU 短路/斷路模擬)"]
        Relay["🚨 實體 E-STOP 緊急剎車硬繼電器 (<10ms)"]
        DriveByWire["🦾 線控底盤執行器 (0x120/0x122)"]
    end

    Compute_Host -->|SOME/IP Zero-Copy MTU 1400| RealTime_Gateway
    RealTime_Gateway -->|以太網轉發 <= 10ms| Safety_MCU
    Safety_MCU -->|CAN-FD 64 Bytes 5Mbps| Physical_Chassis
    FIU -->|CAN_H 短路 GND| Relay
    Relay -->|斷電抱閘| DriveByWire
```

---

### 圖二：全生命週期時序圖 (End-to-End Lifecycle Sequence)

```mermaid
sequenceDiagram
    autonumber
    participant NEXUS as 🧠 Nexus 大腦
    participant ETH as 🌐 SOME/IP 網關
    participant MCU as 🚗 CAN-FD 引擎
    participant FIU as ⚡ FIU 故障注入
    participant RELAY as 🚨 物理繼電器
    participant ACT as 🦾 線控底盤

    Note over NEXUS,ACT: [10ms 硬實時實車通訊主循環啟動]
    NEXUS->>ETH: 派發底盤控制封包 (SOME/IP Service 0x1001)
    ETH->>MCU: Zero-Copy 轉發至 CAN-FD 控制器 (Payload <= 64B)
    MCU->>ACT: 廣播 0x120/0x122 控制幀 (Normal Driving)
    ACT-->>MCU: 底盤輪速與轉角回授 (Ack OK)

    alt 物理短路注入攻擊 (CAN_H 對地短路)
        FIU->>MCU: 注入短路故障 (差分電壓坍塌, TEC > 255)
        MCU->>MCU: 觸發 HARDWARE_MELTDOWN 熔斷 (FTTI <= 50ms)
        MCU->>RELAY: 切斷繼電器使能供電 (<10ms 物理斷電)
        RELAY->>ACT: 釋放機械液壓安全抱閘 (E-STOP Actuated)
        MCU->>MCU: 執行 ZDR 雙重物理覆寫 (0xAA -> 0x00, 0.00MB 殘留)
        Note over MCU,RELAY: 故障排除後 128x 11 隱性位元自癒恢復 (<100ms)
    end
```

---

### 圖三：動態數值與阻尼狀態圖 (State Dynamics & Damping Control)

```mermaid
stateDiagram-v2
    [*] --> HIL_STANDBY: 協議引擎初始化 / 64B 緩衝區預分配
    
    HIL_STANDBY --> NOMINAL_REALTIME_FLOW: 通訊握手通過 (Bus Load < 85%, Offset <= 500ns)

    state NOMINAL_REALTIME_FLOW {
        [*] --> IngressValidate
        IngressValidate --> PayloadForward: DLC <= 64B & MTU <= 1400B
        PayloadForward --> ZdrPurge: 物理置零 0xAA/0x00
        ZdrPurge --> [*]
    }

    NOMINAL_REALTIME_FLOW --> BUS_DEGRADED: 總線負載 > 85% 或 gPTP 偏差 > 500ns
    state BUS_DEGRADED {
        [*] --> InjectKinematicDamping
        InjectKinematicDamping --> ApplyThrottle: 注入 1.35x / 1.25x 運動學平滑阻尼
        ApplyThrottle --> [*]
    }
    BUS_DEGRADED --> NOMINAL_REALTIME_FLOW: 負載與時鐘偏差回落標稱

    NOMINAL_REALTIME_FLOW --> HARDWARE_MELTDOWN: 物理短路 / TEC > 255 / FTTI > 50ms
    BUS_DEGRADED --> HARDWARE_MELTDOWN: 連續 3 幀不可恢復錯誤
    state HARDWARE_MELTDOWN {
        [*] --> ActuateRelay
        ActuateRelay --> HardwareEstopBrake: 繼電器斷電抱閘
        HardwareEstopBrake --> ScrubAllMemory: ZDR 物理清除殘留 0.00MB
    }
    HARDWARE_MELTDOWN --> BUSOFF_RECOVERY: 物理故障清除
    BUSOFF_RECOVERY --> NOMINAL_REALTIME_FLOW: 128 次 11 隱性位元對齊通過
```

---

### 圖四：安全邊界、顯存熔斷與排版隔離圖 (Security Boundaries & Limits)

```mermaid
graph LR
    subgraph Operational_Limits["[車載即時通訊紅線]"]
        OL1["CAN-FD 總線負載率: <= 85.0%"]
        OL2["CAN-FD 單訊框 DLC: <= 64 Bytes"]
        OL3["SOME/IP MTU 上限: <= 1400 Bytes"]
        OL4["gPTP 時鐘偏差: <= 500 ns"]
    end

    subgraph Critical_Gateways["[ASIL-D 容錯硬邊界]"]
        CG1["容錯時間間隔 (FTTI): <= 50.0 ms"]
        CG2["繼電器物理斷電動作: <= 10.0 ms"]
        CG3["ZDR 記憶體殘留指標: 0.00 MB"]
    end

    subgraph Defensive_Responses["[防禦處置動作]"]
        DR1["注入 1.35x 運動學平滑阻尼"]
        DR2["啟動 ASIL-D 繼電器物理斷電 E-STOP"]
        DR3["執行雙重物理覆寫 (0xAA -> 0x00)"]
    end

    OL1 --> DR1
    OL4 --> DR1
    OL2 --> DR2
    CG1 --> DR2
    CG3 --> DR3
```

---

### 表一：系統資源調配、臨界邊界與防禦矩陣表

| 階段別 (Phase) | 核心監控指標 (Metric) | 正常工作規格 (Nominal Spec) | 臨界超標門檻 (Critical Boundary) | 自動防禦處置動作 (Action) | Fallback 逃生路徑 (Fallback Protocol) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress** | CAN-FD 訊框長度 (DLC) | $\le 64\text{ bytes}$ | **$> 64\text{ bytes}$ (封包溢位)** | 立即拋出 `CanFdIngressException` 拒絕穿透 | 丟棄畸變訊框並記錄安全日誌 |
| **Phase 1: Ingress** | SOME/IP 服務識別碼 | 白名單授權服務 | **非授權 Service ID** | 阻斷報文並觸發 `SomeIpProtocolException` | 靜態路由隔離與安全告警 |
| **Phase 2: Staging** | CAN-FD 總線負載率 | $\le 65.0\%$ | **$> 85.0\%$ (總線擁塞)** | 自動切換並注入 **$1.35\times$ 運動學平滑阻尼** | 降頻非關鍵遙測報文 |
| **Phase 2: Staging** | gPTP 時鐘相位偏差 | $\le 100\text{ ns}$ | **$> 500\text{ ns}$ (晶振溫飄)** | 注入 **$1.25\times$ 相位平滑濾波阻尼** | 切換為本機獨立計時孤島 |
| **Phase 3: Compute** | 容錯時間間隔 (FTTI) | $\le 10.0\text{ ms}$ | **$> 50.0\text{ ms}$ (運算逾時)** | 觸發硬體級全系統緊急煞停 (ASIL-D E-STOP) | 釋放機械液壓安全抱閘 |
| **Phase 4: Governance**| 物理短路 / 斷路 | 差分電壓正常 (2.0V) | **CAN_H 短路接地 (TEC > 255)** | 觸發繼電器 $\le 10\text{ms}$ 物理斷電熔斷 | Bus-Off 自癒復位 (<100ms) |
| **Phase 4: Governance**| ZDR 物理銷毀殘留 | 殘留量 $= 0.00\text{ MB}$ | 弱引用指針殘留 $> 0$ | 執行雙重位元物理覆寫 (`0xAA` $\rightarrow$ `0x00`) | 強制 GC 收集並校驗 `ref is None` |
