# 🏛️ SPEC_02: 車載乙太網 SOME/IP 穿透引擎與 gPTP 時鐘同步架構白皮書 (PG-MOD-14-ETH-PTP)

> **最高指揮官**：🎖️ 霸丸總指揮官 Jack Hu (Solo Architect / 唯一終審大印)  
> **執行秘書處**：👩‍💼 小米海關安檢署 ✕ 👑 小幫手鋒線工程隊  
> **專案位置**：`G:\我的雲端硬碟\260803_opencode\03_研發專區\PHANTOM_GRID_Vehicle_Interface\`  
> **法定落款**：`[ RATIFIED & CO-SIGNED BY: 🎖️ COMMANDER JACK HU ✕ 👩‍💼 EXECUTIVE SECRETARY XIAOMI ]`  
> **車規標準**：ISO 26262 ASIL-D ✕ IEEE 802.1AS-2020 (gPTP) ✕ AUTOSAR SOME/IP Protocol  

---

### 📂 模組實體檔案結構樹狀圖 (方案 A: 架構抽屜宣告)

```text
G:\我的雲端硬碟\260803_opencode\03_研發專區\PHANTOM_GRID_Vehicle_Interface\
├── 01_頂層總綱與架構_Specs\
│   └── SPEC_02_Ethernet_SOMEIP_PTP_Contract.md                      # 👈 本規格白皮書 (四圖一表 SSOT)
│
├── 02_基底元素庫_Level0_Elements\
│   └── crates\phantom_vehicle_core\src\
│       └── gptp_hardware_timestamp.rs                               # 802.1AS 網卡硬體時間戳解析內核
│
├── 04_功能模組庫_Level2_Modules\
│   └── ethernet_someip_engine\
│       ├── someip_spec.py                                           # 規格軌 (張量維度、WeakRef 與 ASIL-D 契約)
│       ├── someip_runner.py                                         # 代碼軌 (四階段 Ingress/Staging/Compute/Gov)
│       └── test_someip_closure.py                                   # 三大閉環驗收 (Unit / Stream / ZDR)
│
└── 07_混沌門禁驗收_Level5_Tests\
    ├── task_spec.yaml                                               # 任務宣告檔 (50GB 顯存 / 10ms 延遲門禁)
    ├── run_test_task.py                                             # 黑盒極限雙場景驗收 (ALL 4 TASKS PASSED)
    └── test_hil_ethernet_ptp_e2e.py                                 # SOME/IP 穿透與 gPTP 溫飄混沌測試

```

---

### 圖一：系統總體架構與拓撲圖 (graph TD)

```mermaid
graph TD
    subgraph Sensing_Layer["[Phase 1: 車載感測與時間基準源]"]
        GNSS_PTP["Grandmaster 時鐘源<br/>(GNSS / IEEE 802.1AS UDP 319/320)"]
        LiDAR_Array["LiDAR 點雲陣列<br/>(100Mbps 突發流 MTU 1400)"]
        Camera_4D["4D 環視相機流<br/>(Zero-Copy Pinned Mem)"]
    end

    subgraph Ethernet_Core["[Phase 2 & 3: SOME/IP & gPTP 車載通訊引擎]"]
        TSN_Switch["TSN 車載乙太網交換網關<br/>(1000BASE-T1 / VN5640)"]
        PTP_Engine["gPTP 相位校正與阻尼狀態機<br/>(Peer Delay / 1.25x Damping)"]
        SOMEIP_Dispatcher["SOME/IP 零拷貝調度器<br/>(RingBuffer / PayloadContainer)"]
    end

    subgraph High_Compute_Domain["[Phase 4: 自動駕駛算力中樞與治理]"]
        Perception_4D["PHANToM 4D 幾何融合引擎<br/>(Level 3 Orchestrator)"]
        Safe_Guard["顯存與延遲哨兵<br/>(Latency <= 10ms / FTTI <= 50ms)"]
        ZDR_Engine["ZDR 物理清零銷毀中樞<br/>(0xAA -> 0x00 / 0.00MB 殘留)"]
    end

    GNSS_PTP -->|802.1AS 硬體時間戳| PTP_Engine
    LiDAR_Array -->|Raw Packets| TSN_Switch
    Camera_4D -->|DMA 映射| TSN_Switch
    TSN_Switch --> SOMEIP_Dispatcher
    PTP_Engine --> SOMEIP_Dispatcher
    SOMEIP_Dispatcher --> Perception_4D
    Perception_4D --> Safe_Guard
    Safe_Guard --> ZDR_Engine

```

===

### 圖二：全生命週期時序互動流向圖 (Sequence Interaction Flow)

```mermaid
sequenceDiagram
    autonumber
    actor Grandmaster as PTP Grandmaster (GNSS)
    participant Engine as gPTP & SOME/IP Engine
    participant RingBuf as 靜態環形隊列 (SomeIpPayloadContainer)
    participant FSM as 動態阻尼狀態機
    participant ZDR as ZDR 物理銷毀中樞

    Grandmaster->>Engine: Sync 報文與 Follow_Up 硬體時間戳 (t1, t2)
    Engine->>Grandmaster: Pdelay_Req 與接收 Pdelay_Resp (t3, t4)
    Engine->>Engine: 計算 Peer Delay 與時鐘偏移 Offset = [(t2-t1)-(t4-t3)]/2
    alt 時鐘偏差 > 500ns 且 <= 2000ns (晶振溫飄)
        Engine->>FSM: 觸發 1.25x 晶振相位平滑阻尼濾波 (PTP_DAMPED)
    else 時鐘偏差 > 2000ns (主時鐘源中斷 > 150ms)
        Engine->>FSM: 切入 ISOLATED_LOCAL_CLOCK 本機孤島計時模式
    else 標稱狀態 (Offset <= 100ns)
        Engine->>FSM: 維持 1.0x 標稱增益 (ETH_NOMINAL)
    end

    Engine->>RingBuf: 壓入 SOME/IP 4D 點雲幀 (Service: 0x1001, Method: 0x0001)
    RingBuf->>FSM: 零拷貝提取對齊數據流進行特徵解算 (延遲 <= 10.0ms)
    FSM->>ZDR: 交付特徵並終結傳輸暫存
    ZDR->>ZDR: 雙重原地清零 (0xAA -> 0x00)
    ZDR->>ZDR: 斷言弱引用歸零 (assert weakref() is None)
    ZDR-->>Engine: 簽發 SHA-256 狀態收執 (WORM-ETH-...)
   
```

---

### 圖三：動態數值與阻尼狀態轉移圖 (State Dynamics & Damping Control)

```mermaid
 stateDiagram-v2
    [*] --> ETH_STANDBY : 網卡驅動初始化與環形緩衝池置備
    ETH_STANDBY --> ETH_NOMINAL : gPTP 對齊 (Offset <= 100ns) 且 丟包率 = 0

    state ETH_NOMINAL {
        [*] --> HighThroughput : 100Mbps 零拷貝穿透
        HighThroughput --> LatencyGuard : 端到端延遲 <= 10.0ms
    }

    ETH_NOMINAL --> PTP_DAMPED : 時鐘偏移 500ns < Offset <= 2000ns
    state PTP_DAMPED {
        [*] --> PhaseFiltering : 注入 1.25x 平滑阻尼
        PhaseFiltering --> JitterSuppression : 抑制高頻相位抖動 (P99 <= 100ns)
    }

    PTP_DAMPED --> ETH_NOMINAL : 時鐘偏移收斂恢復 <= 500ns

    ETH_NOMINAL --> CONGESTION_DEGRADED : 網關丟包率 > 1e-6
    state CONGESTION_DEGRADED {
        [*] --> DropNonCritical : 啟用 1.35x 稀疏採樣阻尼
        DropNonCritical --> PrioritizeControl : 僅保留關鍵感知特徵
    }

    CONGESTION_DEGRADED --> ETH_NOMINAL : 佇列深度回落，丟包率歸零

    PTP_DAMPED --> CRITICAL_MELTDOWN : Offset > 2000ns (Grandmaster 丟失 > 150ms)
    CONGESTION_DEGRADED --> CRITICAL_MELTDOWN : 延遲超出 45ms (逼近 50ms FTTI 上限)

    state CRITICAL_MELTDOWN {
        [*] --> IsolatedClockMode : 切換至本機孤島計時 (2.0x 阻尼)
        IsolatedClockMode --> ZDR_Scrub : 執行 0xAA -> 0x00 物理銷毀
    }

    CRITICAL_MELTDOWN --> ETH_NOMINAL : 時鐘源重連且偏差回歸 <= 100ns (秒級自癒)
  
```

---

### 圖四：安全邊界、顯存熔斷與幾何防護隔離圖 (Security Boundary & Safety Fence)

```mermaid
graph LR
    subgraph Clock_Safety_Boundaries["[時鐘同步安全邊界]"]
        C1["標稱時鐘偏差: Offset <= 100ns"]
        C2["阻尼警戒線: 500ns < Offset <= 2000ns"]
        C3["熔斷極限: Offset > 2000ns (孤島單機計時)"]
    end

    subgraph Throughput_Boundaries["[吞吐與延遲邊界]"]
        T1["端到端傳輸延遲: <= 10.0ms"]
        T2["網關丟包率上限: <= 1e-6"]
        T3["RingBuffer 佇列深度: <= 256 幀 (MTU 1400B)"]
    end

    subgraph Defense_Actions["[ASIL-D 防護處置動作]"]
        D1["1.25x 晶振相位平滑阻尼"]
        D2["1.35x 稀疏特徵降級傳輸"]
        D3["ZDR 0xAA -> 0x00 雙重覆寫物理銷毀 (0.00MB 殘留)"]
    end

    Clock_Safety_Boundaries --> D1
    Throughput_Boundaries --> D2
    Clock_Safety_Boundaries --> D3
    Throughput_Boundaries --> D3
   
```

---

### 表一：系統資源調配、臨界邊界與防禦矩陣表

| 階段別 (Phase) | 核心監測指標 | 標稱安全區間 (Nominal) | 臨界溢出閾值 (Critical Limit) | 觸發防禦機制與熔斷動作 (Defense Policy) | 降級模式狀態 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress**<br/>時鐘同步精度 | **gPTP 時間偏差**<br/>(`ptp_offset_ns`) | <= 100 ns | **> 500 ns**<br/>(時鐘相位發散) | 注入 1.25x 晶振平滑阻尼濾波；若 > 2000 ns 判定 Grandmaster 失聯，強制切換至本機孤島計時。 | 啟用時鐘平滑阻尼 / 孤島計時 |
| **Phase 1: Ingress**<br/>報文格式合約 | **SOME/IP Header ID**<br/>(`service_id`, `method_id`) | 規範定義集合內<br/>(0x1001, 0x1002, 0x2001, 0x3001) | **未註冊 Service ID**<br/>(非法未授權封包) | Ingress 閘門即刻硬阻斷拋出 `SomeIpProtocolException`，嚴禁非法數據侵入內部匯流排。 | 非法幀物理丟棄 |
| **Phase 2: Staging**<br/>零拷貝隊列緩衝 | **網關丟包率**<br/>(`packet_drop_ratio`) | 0% | **> 1e-6**<br/>(網關擁塞溢出) | 觸發 Zero-Copy 靜態環形佇列重置，啟用 1.35x 剛性特徵降採樣，截斷非關鍵高頻點雲。 | 稀疏點雲降級傳輸 |
| **Phase 3: Compute**<br/>穿透端到端延遲 | **網關穿透延遲**<br/>(`gateway_latency_ms`) | <= 5.0 ms | **> 10.0 ms**<br/>(逼近傳輸極限) | 啟用仲裁優先級搶佔，強制保障控制與感知首要幀穿透，拋棄背景遙測封包。 | 優先級搶佔通訊保證 |
| **Phase 4: Governance**<br/>記憶體物理銷毀 | **ZDR 傳輸緩衝抹除確認**<br/>(`zdr_buffer_cleared`) | True (0 殘留) | **False**<br/>(殘留髒數據) | 執行 0xAA -> 0x00 物理覆寫清零，斷言 weakref is None，簽署 SHA-256 狀態收執。 | 傳輸緩衝物理清毀 |

------

### 表一：系統資源調配、臨界邊界與防禦矩陣表

| 階段別 (Phase) | 核心監測指標 | 標稱安全區間 (Nominal) | 臨界溢出閾值 (Critical Limit) | 觸發防禦機制與熔斷動作 (Defense Policy) | 降級模式狀態 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress**<br/>時鐘同步精度 | **gPTP 時間偏差**<br/>(`ptp_offset_ns`) | <= 100 ns | **> 500 ns**<br/>(時鐘相位發散) | 注入 1.25x 晶振平滑阻尼濾波；若 > 2000 ns 判定 Grandmaster 失聯，強制切換至本機孤島計時。 | 啟用時鐘平滑阻尼 / 孤島計時 |
| **Phase 1: Ingress**<br/>報文格式合約 | **SOME/IP Header ID**<br/>(`service_id`, `method_id`) | 規範定義集合內<br/>(0x1001, 0x1002, 0x2001, 0x3001) | **未註冊 Service ID**<br/>(非法未授權封包) | Ingress 閘門即刻硬阻斷拋出 `SomeIpProtocolException`，嚴禁非法數據侵入內部匯流排。 | 非法幀物理丟棄 |
| **Phase 2: Staging**<br/>零拷貝隊列緩衝 | **網關丟包率**<br/>(`packet_drop_ratio`) | 0% | **> 1e-6**<br/>(網關擁塞溢出) | 觸發 Zero-Copy 靜態環形佇列重置，啟用 1.35x 剛性特徵降採樣，截斷非關鍵高頻點雲。 | 稀疏點雲降級傳輸 |
| **Phase 3: Compute**<br/>穿透端到端延遲 | **網關穿透延遲**<br/>(`gateway_latency_ms`) | <= 5.0 ms | **> 10.0 ms**<br/>(逼近傳輸極限) | 啟用仲裁優先級搶佔，強制保障控制與感知首要幀穿透，拋棄背景遙測封包。 | 優先級搶佔通訊保證 |
| **Phase 4: Governance**<br/>記憶體物理銷毀 | **ZDR 傳輸緩衝抹除確認**<br/>(`zdr_buffer_cleared`) | True (0 殘留) | **False**<br/>(殘留髒數據) | 執行 0xAA -> 0x00 物理覆寫清零，斷言 weakref is None，簽署 SHA-256 狀態收執。 | 傳輸緩衝物理清毀 |

---

