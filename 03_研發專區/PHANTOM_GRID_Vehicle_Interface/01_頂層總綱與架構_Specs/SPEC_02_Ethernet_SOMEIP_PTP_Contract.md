# PHANToM Grid 技術白皮書：Automotive Ethernet SOME/IP & gPTP Clock Contract
**模組代號** : PG-MOD-14-ETH-PTP
**架構階層** : 04_功能模組庫_Level2_Modules/ethernet_someip_engine/ / 01_頂層總綱與架構_Specs/
**目標契約** : 01_頂層總綱與架構_Specs/SPEC_02_Ethernet_SOMEIP_PTP_Contract.md
**車規等級** : ISO 26262 ASIL-D / IEEE 802.1AS (gPTP) / AUTOSAR SOME/IP Protocol

---

📌 一、模組核心定位與設計規範
本模組為 PHANToM Grid 車載環境中負責超高頻寬、高精準度時空的「骨幹通訊大動脈」：
1. **SOME/IP 零拷貝穿透 (Zero-Copy Penetration)**：以靜態預分配環形緩衝區接收 4D 點雲與環視影像流，端到端穿透網關延遲嚴格鎖定在 10ms 內，避免動態記憶體分配引發垃圾回收抖動。
2. **IEEE 802.1AS gPTP 納秒級對齊**：全域時鐘偏移控制在 <= 500ns 以內，當偵測到晶振溫飄時，平滑施加 1.25x 相位阻尼濾波。
3. **ASIL-D 網關壅塞防禦與 ZDR 物理銷毀**：封包丟失率一旦超過 10^-6 即刻切入稀疏點雲降級傳輸；模組生命週期結束後強制執行 0xAA -> 0x00 雙重覆寫原地清零。

---

## 🏛️ 二、標準四圖一表架構體系
## 圖一：系統總體拓撲圖 (System Topology)

```mermaid
graph TD
    subgraph Sensing_Layer["車載感測與時間基準源"]
        GNSS_PTP["Grandmaster 時鐘源 (GNSS / IEEE 802.1AS)"]
        LiDAR_Array["LiDAR 點雲陣列 (100 Mbps)"]
        Camera_4D["4D 環視相機流 (Zero-Copy Pinned Mem)"]
    end

    subgraph Ethernet_Core["SOME/IP & gPTP 車載通訊引擎"]
        TSN_Switch["TSN 車載乙太網交換網關"]
        PTP_Engine["gPTP 相位校正與阻尼狀態機"]
        SOMEIP_Dispatcher["SOME/IP 零拷貝調度器 (RingBuffer)"]
    end

    subgraph High_Compute_Domain["自動駕駛算力中樞 (Orin / Thor)"]
        Perception_4D["PHANToM 4D 幾何融合引擎"]
        Safe_Guard["顯存哨兵 (VRAM Guard < 50GB)"]
        ZDR_Engine["ZDR 物理清零銷毀中樞"]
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

## 圖二：全生命週期時序流向圖 (Sequence Diagram)

```mermaid
sequenceDiagram
    autonumber
    actor Grandmaster as PTP Grandmaster (GNSS)
    participant Engine as gPTP & SOME/IP Engine
    participant RingBuf as 靜態環形隊列 (Zero-Copy)
    participant FSM as 動態阻尼狀態機
    participant ZDR as ZDR 物理銷毀中樞

    Grandmaster->>Engine: Sync 報文與 Follow_Up 硬體時間戳
    Engine->>Engine: 計算 Peer Delay 與時鐘偏移 (Offset <= 500ns)
    alt 時鐘偏移 > 500ns (晶振溫飄)
        Engine->>FSM: 觸發 1.25x 晶振相位平滑阻尼濾波
    else 標稱狀態
        Engine->>FSM: 維持 1.0x 標稱相位增益
    end
    Engine->>RingBuf: 壓入 SOME/IP 4D 點雲幀
    RingBuf->>FSM: 提取對齊數據流進行融合計算
    FSM->>ZDR: 交付特徵並終結傳輸暫存
    ZDR->>ZDR: 雙重原地清零 (0xAA -> 0x00)
    ZDR->>ZDR: 斷言弱引用歸零 (weakref is None)
    ZDR-->>Engine: 簽發 SHA-256 審計收執

```

## 圖三：動態數值與阻尼狀態轉移圖 (State Dynamics)

```mermaid
stateDiagram-v2
    [*] --> ETH_STANDBY : 網卡驅動初始化與環形池置備
    ETH_STANDBY --> ETH_NOMINAL : gPTP 對齊 (Offset <= 500ns) 且 丟包率 = 0
    
    state ETH_NOMINAL {
        [*] --> HighThroughput : 100Mbps 零拷貝穿透
        HighThroughput --> LatencyGuard : 端到端延遲 <= 10ms
    }

    ETH_NOMINAL --> PTP_DAMPED : 時鐘偏移 500ns < Offset <= 2000ns
    state PTP_DAMPED {
        [*] --> PhaseFiltering : 注入 1.25x 平滑阻尼
        PhaseFiltering --> JitterSuppression : 抑制高頻相位抖動
    }

    PTP_DAMPED --> ETH_NOMINAL : 時鐘偏移恢復 <= 500ns

    ETH_NOMINAL --> CONGESTION_DEGRADED : 網關丟包率 > 10^-6
    state CONGESTION_DEGRADED {
        [*] --> DropNonCritical : 啟用 1.35x 稀疏採樣阻尼
        DropNonCritical --> PrioritizeControl : 僅保留關鍵感知特徵
    }

    CONGESTION_DEGRADED --> ETH_NOMINAL : 隊列深度回落，丟包率歸零

    PTP_DAMPED --> CRITICAL_MELTDOWN : Offset > 2000ns (Grandmaster 丟失)
    CONGESTION_DEGRADED --> CRITICAL_MELTDOWN : 延遲超出 45ms (逼近 FTTI 上限)
    
    state CRITICAL_MELTDOWN {
        [*] --> IsolatedClockMode : 切換至本機單機計時
        IsolatedClockMode --> ZDR_Scrub : 執行 0xAA -> 0x00 物理銷毀
    }

```

## 圖四：安全邊界、顯存熔斷與幾何防護隔離圖 (Security Boundary)

```mermaid
graph LR
    subgraph Clock_Safety_Boundaries["[時鐘同步安全邊界]"]
        C1["標稱時鐘偏移: Offset <= 100ns"]
        C2["阻尼警戒線: 500ns < Offset <= 2000ns"]
        C3["熔斷極限: Offset > 2000ns (孤島單機計時)"]
    end

    subgraph Throughput_Boundaries["[吞吐與延遲邊界]"]
        T1["端到端傳輸延遲: <= 10.0ms"]
        T2["網關丟包率上限: <= 10^-6"]
        T3["RingBuffer 佇列深度: <= 256 幀"]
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
---

### 表一：系統資源調配、臨界邊界與防禦矩陣表

| 階段別 (Phase) | 核心監測指標 | 標稱安全區間 (Nominal) | 臨界溢出閾值 (Critical Limit) | 觸發防禦機制與熔斷動作 (Defense Policy) | 降級模式狀態 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress**<br/>時鐘同步精度 | **gPTP 時間偏差**<br/>(`ptp_offset_ns`) | <= 100 ns | **> 500 ns**<br/>(時鐘相位發散) | 注入 1.25x 晶振平滑阻尼濾波；若 > 2000 ns 判定 Grandmaster 失聯，強制切換至本機孤島計時。 | 啟用時鐘平滑阻尼 / 孤島計時 |
| **Phase 1: Ingress**<br/>報文格式合約 | **SOME/IP Header ID**<br/>(`service_id`, `method_id`) | 規範定義集合內 | **未註冊 Service ID**<br/>(非法未授權封包) | Ingress 閘門即刻硬阻斷拋出 `SomeIpProtocolException`，嚴禁非法數據侵入內部匯流排。 | 非法幀物理丟棄 |
| **Phase 2: Staging**<br/>零拷貝隊列緩衝 | **網關丟包率**<br/>(`packet_drop_ratio`) | 0% | **> 1e-6**<br/>(網關擁塞溢出) | 觸發 Zero-Copy 靜態環形佇列重置，啟用 1.35x 剛性特徵降採樣，截斷非關鍵高頻點雲。 | 稀疏點雲降級傳輸 |
| **Phase 3: Compute**<br/>穿透端到端延遲 | **網關穿透延遲**<br/>(`gateway_latency_ms`) | <= 5.0 ms | **> 10.0 ms**<br/>(逼近傳輸極限) | 啟用仲裁優先級搶佔，強制保障控制與感知首要幀穿透，拋棄背景遙測封包。 | 優先級搶佔通訊保證 |
| **Phase 4: Governance**<br/>記憶體物理銷毀 | **ZDR 傳輸緩衝抹除確認**<br/>(`zdr_buffer_cleared`) | True (0 殘留) | **False**<br/>(殘留髒數據) | 執行 0xAA -> 0x00 物理覆寫清零，斷言 weakref is None，簽署 SHA-256 狀態收執。 | 傳輸緩衝物理清毀 |
