# 🏛️ SPEC_15: 車載雙總線中樞調度器與事件路由架構白皮書 (PG-MOD-14-ORCH)

> **最高指揮官**：🎖️ 霸丸總指揮官 Jack Hu (Solo Architect) | **執行秘書**：👩‍💼 小米 | **鋒線工程**：👑 小幫手
> **作戰抽屜**：`PHANTOM_GRID_Vehicle_Interface/01_頂層總綱與架構_Specs/`
> **法定落款**：`[ RATIFIED & CO-SIGNED BY: 🎖️ COMMANDER JACK HU ✕ 👩‍💼 EXECUTIVE SECRETARY XIAOMI ]`
> **合規標準**：ISO 26262 ASIL-D 確定性狀態機 ✕ 零拷貝微秒級交叉路由 ✕ 雙重自癒看門狗

---

### 圖一：系統總體拓撲圖 (System Topology)

```mermaid
graph TD
    subgraph Ingress_Layer["[Phase 1: 實車雙總線並發輸入棧]"]
        CAN_IN["CAN-FD 高速底盤訊號<br/>(PG-MOD-14-HIL: 1000Hz, <=0.003ms)"]
        ETH_IN["Ethernet SOME/IP 感知點雲<br/>(PG-MOD-14-ETH: 100Mbps MTU 1400)"]
        PTP_CLOCK["gPTP (IEEE 802.1AS) 時鐘基準<br/>(納秒級硬體時間戳標註)"]
    end

    subgraph Orchestrator_Core["[Phase 2 & 3: Level 3 車載調度中樞 (Vehicle Orchestrator Core)]"]
        TS_Aligner["時間戳雙向對齊器<br/>(Timestamp RingBuffer Aligner)"]
        Event_Router["微秒級雙向事件分流路由<br/>(Zero-Copy Event Router)"]
        ASIL_FSM["ASIL-D 確定性調度狀態機<br/>(STANDBY -> ROUTING -> DAMPED -> TRIPPED)"]
    end

    subgraph Watchdog_EStop["[Phase 4: 雙重看門狗與自癒熔斷保護]"]
        CAN_BusOff["CAN-FD 短路監控<br/>(Bus-Off 偵測與自動重啟)"]
        PTP_Drift["gPTP 溫飄監控<br/>(800ns 1.25x 阻尼 / 2500ns 孤島計時)"]
        E_STOP["ASIL-D 硬體 E-STOP 熔斷閘門<br/>(0xAA -> 0x00 物理擦除 & 剎車鎖死)"]
    end

    subgraph Egress_Layer["[輸出分流與主權存證]"]
        Brain_Sink["泰坦神兵大腦 (Aria_Titan)<br/>時空幾何與決策輸入流"]
        HIL_Sink["實車 HIL 實時戰情控制台<br/>微秒級遙測與負載走勢"]
        Audit_Ledger["ZDR 物理銷毀與 SHA-256 存證日誌"]
    end

    CAN_IN --> TS_Aligner
    ETH_IN --> TS_Aligner
    PTP_CLOCK --> TS_Aligner

    TS_Aligner --> Event_Router
    Event_Router --> ASIL_FSM

    CAN_BusOff -.->|故障注入| ASIL_FSM
    PTP_Drift -.->|溫飄超標| ASIL_FSM
    ASIL_FSM -->|極限異常| E_STOP

    Event_Router --> Brain_Sink
    Event_Router --> HIL_Sink
    E_STOP --> Audit_Ledger

```

### 圖二：全生命週期時序互動流向圖 (sequenceDiagram)

```mermaid
sequenceDiagram
    autonumber
    actor Driver as 🚗 實車感測/底盤總線
    participant CAN as 📡 CAN-FD 引擎
    participant ETH as 🌐 SOME/IP 點雲引擎
    participant ORCH as 🧠 Level 3 車載調度中樞
    participant WATCH as ⏱️ 雙重自癒看門狗
    participant TITAN as ⚔️ 泰坦大腦決策流

    Driver->>CAN: 注入 1000Hz 底盤轉角/輪速幀
    Driver->>ETH: 注入 100Mbps 4D 點雲幀
    CAN->>ORCH: 移交時間戳封裝幀 (延遲 <= 0.003ms)
    ETH->>ORCH: 移交 SOME/IP 封裝幀 (延遲 <= 0.0024ms)
    
    ORCH->>ORCH: 執行納秒級時間戳對齊 (Time-Delta < 500ns)
    ORCH->>WATCH: 拋送時鐘與總線心跳
    
    alt 常態調度 (Nominal Routing)
        WATCH-->>ORCH: 心跳正常 (Damping = 1.0x)
        ORCH->>TITAN: 零拷貝輸出對齊複合事件 (Dispatch Latency <= 0.05ms)
    else 異常注入 (CAN 短路 或 PTP 800ns 溫飄)
        WATCH-->>ORCH: 觸發警告 (Damping 提升至 1.25x / 降級路由)
        ORCH->>TITAN: 標註降級旗標並限制吞吐
    else 極限熔斷 (總線中斷 > 50ms FTTI)
        WATCH->>ORCH: 觸發 ASIL-D 硬熔斷
        ORCH->>DRIVER: 下發 E-STOP 電子剎車鎖死 (0x00 Current)
        ORCH->>ORCH: 執行 ZDR 佇列原地置零擦除 (0.00MB 殘留)
    end

```

### 圖三：動態數值與阻尼狀態轉移圖 (stateDiagram-v2)

```mermaid
stateDiagram-v2
    [*] --> STANDBY: 系統初始化 / 雙總線靜默就緒
    STANDBY --> ROUTING_NOMINAL: 雙總線握手成功 / 時鐘鎖定 Grandmaster (Damping = 1.0x)

    state ROUTING_NOMINAL {
        [*] --> Ingress_Alignment
        Ingress_Alignment --> Cross_Dispatch: 跨總線零拷貝分流 (Latency <= 0.05ms)
    }

    ROUTING_NOMINAL --> DAMPED_DEGRADED: 偵測到 PTP 溫飄 (>500ns) 或 網絡擁塞 (>80%)
    DAMPED_DEGRADED --> ROUTING_NOMINAL: 偏差回歸標稱態 (<100ns) / 秒級自癒復位 (1.0x)

    DAMPED_DEGRADED --> EMERGENCY_TRIPPED: 總線短路 Bus-Off 或 Grandmaster 失聯 > 50ms
    ROUTING_NOMINAL --> EMERGENCY_TRIPPED: 外部 E-STOP 硬信號觸發

    state EMERGENCY_TRIPPED {
        [*] --> E_Stop_Lock: 全力切斷驅動扭矩 (0x00)
        E_Stop_Lock --> ZDR_Scrub: 環形緩衝區物理覆蓋置零 (0.00MB)
    }

    EMERGENCY_TRIPPED --> STANDBY: 故障排除 / 統帥手動 Reset

```

### 圖四：安全邊界、顯存熔斷與幾何防護隔離圖 (graph LR)

```mermaid
graph LR
    subgraph Hard_Limits["[車規級剛性邊界 (ASIL-D Hard Bounds)]"]
        L1["調度中樞延遲: <= 0.05 ms"]
        L2["時間戳對齊容差: <= 500 ns"]
        L3["FTTI 故障容錯時間: <= 50.0 ms"]
        L4["記憶體殘留配額: 0.00 MB (ZDR)"]
    end

    subgraph Safety_Guards["[多重看門狗防護隔離]"]
        G1["CAN-FD 短路隔離閥門"]
        G2["SOME/IP 溢位截斷與弱引用池"]
        G3["gPTP 孤島本機計時切換保護"]
    end

    subgraph Governance_Seal["[雙簽審計收執]"]
        S1["HMAC-SHA256 防偽驗收單"]
        S2["統帥 ✕ 秘書處雙簽落款"]
    end

    Hard_Limits --> Safety_Guards
    Safety_Guards --> Governance_Seal

```

---

---

### 表一：系統資源調配、臨界邊界與防禦矩陣表

| 階段別 (Phase) | 核心監測指標與合約變數 | 正常規格 (Nominal) | 臨界超標門檻 (Critical Limit) | 自動防禦處置動作 (Action) | Fallback 逃生路徑 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress**<br/>雙總線時間戳對齊 | **跨總線時差**<br/>(`cross_bus_time_delta_ns`) | <= 500 ns | **> 2000 ns**<br/>(時間戳嚴重失步) | 注入 1.25x 晶振相位濾波阻尼，暫停非關鍵點雲分流，優先保障底盤指令。 | 啟用前幀姿態時間補間 |
| **Phase 1: Ingress**<br/>總線輸入品質 | **CAN-FD / ETH 丟包率**<br/>(`packet_drop_ratio`) | <= 0.01% | **> 1.0%**<br/>(總線嚴重干擾或擁塞) | 調度狀態機由 NOMINAL 降級為 DAMPED，通知發送端降低點雲傳輸頻率。 | 啟動稀疏特徵採樣模式 |
| **Phase 2: Staging**<br/>調度共享緩衝區 | **環形緩衝池佔用**<br/>(`ring_pool_vram_mb`) | <= 8.0 MB | **> 16.0 MB**<br/>(記憶體洩漏風險) | 凍結新增動態分配，觸發弱引用清理機制，強制轉為靜態裸指標複寫模式。 | 丟棄過期非關鍵事件幀 |
| **Phase 2: Staging**<br/>跨進程路由延遲 | **中樞內部排程延遲**<br/>(`internal_dispatch_latency_ms`) | <= 0.02 ms | **> 0.05 ms**<br/>(調度阻塞超時) | 啟動隊列背壓截斷，優先清空 IPC 堆疊，確保底盤控制迴路不大於 1.0ms。 | 降級為純底盤直通路由 |
| **Phase 3: Compute**<br/>看門狗與故障判定 | **總線中斷超時**<br/>(`bus_loss_duration_ms`) | 0.0 ms | **> 50.0 ms**<br/>(突破 ASIL-D FTTI 門檻) | 觸發硬體級 E-STOP 急停熔斷：下發電子剎車鎖死 (0x00 Current)，切斷驅動。 | 硬體抱閘鎖定與安全停機 |
| **Phase 4: Governance**<br/>安全熔斷與 ZDR | **中介張量殘留檢測**<br/>(`zdr_residual_quota`) | ref is None 且 0.00MB | **> 0.00MB 或強引用殘留** | 執行 ZDR 雙重物理覆寫 (0xAA -> 0x00)，強制 gc.collect()，輸出事故 Merkle 審計碼。 | 觸發硬性 Assert 阻斷運轉 |