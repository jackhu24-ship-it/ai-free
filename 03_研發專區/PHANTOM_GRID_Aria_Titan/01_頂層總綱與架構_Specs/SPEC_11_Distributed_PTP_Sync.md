# PHANToM Grid 技術白皮書：分散式叢集微秒級 PTP 時鐘同步器 (PG-MOD-11-PTP)

**模組代號**：PG-MOD-11-PTP
**架構階層**：04_功能模組庫_Level2_Modules/distributed_ptp_sync/
**上游依賴**：dual_stream_ptp_aligner (SPEC_17), cluster_consensus_dvp (SPEC_07)
**下游介面**：edge_perception_stream (SPEC_06), nexus_master_brain (SPEC_13)
**規範版本**：v2.6.0-phantom-titan
**安全等級**：ISO 26262 ASIL-D 硬即時納秒時鐘約束 / IEEE 1588v2 (gPTP) / ZDR 0.00MB
**法定落款**：[ RATIFIED & CO-SIGNED BY: 🎖️ COMMANDER JACK HU ✕ 👩‍💼 EXECUTIVE SECRETARY XIAOMI ]

---

### 📁 模組實體檔案結構樹狀圖 (方案 A: 架構抽屜宣告)

```text
PHANTOM_GRID_Aria_Titan\
├── 01_頂層總綱與架構_Specs\
│   └── SPEC_11_Distributed_PTP_Sync.md          # [本檔案] 分散式 PTP 時鐘同步白皮書
├── 02_基底元素庫_Level0_Elements\
│   └── ptp_nanosecond_clock_core.py             # Level 0: Linux PHC / Windows 原生納秒時鐘原語
├── 03_原子小配件_Level1_Parts\
│   └── clock_drift_kalman_filter.py             # Level 1: 卡爾曼濾波晶振溫飄補償配件
├── 04_功能模組庫_Level2_Modules\
│   └── distributed_ptp_sync\
│       ├── __init__.py                          # 模組對外介面
│       ├── ptp_spec.py                          # Level 2 軌道 B: 時鐘契約、PTP 報文格式與邊界
│       ├── ptp_runner.py                        # Level 2 軌道 A: 四階段狀態機與 1.35x 頻率阻尼
│       └── test_closure.py                      # Level 2: 三大工程閉環單元測試
└── 07_混沌門禁驗收_Level5_Tests\
    └── test_ptp_sync_e2e_isolation.py           # Level 5: 雙場景 1,500 次時鐘抖動與斷網壓測

```

### 圖一：系統總體架構與拓撲圖 (graph TD)

```mermaid
   graph TD
    Grandmaster["📡 外部硬體主時鐘 (GPS / IEEE 1588 Grandmaster)"] --> IngressNIC["⚡ 硬體時間戳網卡 (NIC Hardware Timestamping)"]
    
    subgraph VRAMGuard["Global VRAMGuard Ceiling (50.0 GiB)"]
        IngressNIC --> StagingPool["🧪 Level 0: 納秒時鐘暫存池 (ptp_nanosecond_clock_core.py)"]
        IngressNIC -->|"> 50GB Alert"| Meltdown["Hard Circuit Breaker 阻斷並拒絕新流"]
    end

    subgraph ClockEngine["PG-MOD-11 PTP 雙軌引擎 (Level 2)"]
        StagingPool --> SpecB["📜 軌道 B: 時鐘協議與封包契約 (ptp_spec.py)"]
        SpecB --> RunnerA["⚙️ 軌道 A: 四階段狀態機 (ptp_runner.py)"]
        RunnerA --> KalmanFilter["📐 卡爾曼濾波晶振溫飄動態補償器 (clock_drift_kalman_filter.py)"]
    end

    KalmanFilter -->|"Skew <= 2.0ms"| MasterBrain["🧠 Level 3: 泰坦中樞編排大腦 (SPEC_13)"]
    KalmanFilter -->|"Skew <= 2.0ms"| Swarm["🚗 Level 2: 異質叢集共識引擎 (SPEC_07)"]
    KalmanFilter -->|"Skew > 2.0ms 異常"| DampedSync["🛡️ 啟用 1.35x 剛性時鐘頻率平滑拉回"]

    RunnerA --> Purge["🔒 ZDR: 歷史時序對齊暫存清零 (0xAA -> 0x00) & gc.collect()"]
    Purge --> WORM["📜 WORM: SHA-256 時鐘校準收執存證 (PG-RECEIPT-11)"]

```

### 圖二：全生命週期時序互動流向圖 (sequenceDiagram)

```mermaid
   sequenceDiagram
    autonumber
    actor GM as 📡 主時鐘源 (Grandmaster)
    participant NIC as ⚡ 網卡硬體時間戳
    participant Runner as ⚙️ PTP 狀態機 (Runner A)
    participant Kalman as 📐 卡爾曼濾波器 (Level 1)
    participant FSM as 🧠 泰坦中樞大腦 (SPEC_13)
    participant ZDR as 🔒 ZDR 物理銷毀引擎

    GM->>NIC: 廣播 Sync 報文 (帶硬體發送時間戳 T1)
    NIC->>Runner: 接收 Delay_Req 報文並標記接收時間戳 T4
    Runner->>Kalman: 計算往返傳輸時延與偏差 Offset = ((T2-T1) - (T4-T3)) / 2
    Kalman-->>Runner: 返回濾波後時鐘漂移 skew_ms
    alt skew_ms <= 0.5ms (標稱極佳)
        Runner->>Runner: 標稱 1.0x 推進，維持 PTP_LOCKED 狀態
    else 0.5ms < skew_ms <= 2.0ms (環境溫飄微漂移)
        Runner->>Runner: 狀態機躍遷 DAMPED_SLEW，強制施加 1.35x 頻率拉回阻尼
    else skew_ms > 2.0ms 連續 3 週期 (嚴重時鐘失步)
        Runner->>Runner: 觸發 CLOCK_FREEZE 抱閘，通知全域安全停機
    end
    Runner->>FSM: 分發微秒級絕對標準時鐘標籤 (Latency <= 0.005ms)
    Runner->>ZDR: 觸發時鐘中介換算矩陣物理銷毀
    ZDR->>ZDR: 雙重覆寫 (0xAA -> 0x00) 原地置零
    ZDR-->>Runner: 確證殘留嚴格等於 0.000000 MB

```

### 圖三：ASIL-D 時鐘狀態機躍遷圖 (stateDiagram-v2)

```mermaid
   stateDiagram-v2
    [*] --> PTP_INIT: 系統通電初始化 / 網卡時間戳驅動綁定
    PTP_INIT --> SYNC_INGRESS: 接收 Sync / Follow_Up 報文
    
    SYNC_INGRESS --> CLOCK_COMPUTE: CRC64 校驗通過且封包完整
    SYNC_INGRESS --> SYNC_FAULT: 封包丟失 / 網卡中斷逾時
    
    CLOCK_COMPUTE --> PTP_LOCKED: 時鐘偏差 skew <= 0.5ms (1.0x 標稱)
    CLOCK_COMPUTE --> DAMPED_SLEW: 偏差 0.5ms < skew <= 2.0ms (啟用 1.35x 剛性阻尼)
    
    DAMPED_SLEW --> PTP_LOCKED: 卡爾曼收斂平滑拉回
    DAMPED_SLEW --> CLOCK_FREEZE: 連續 3 週期 skew > 2.0ms (時鐘失步抱閘)
    
    PTP_LOCKED --> GOVERNANCE_PURGE: 派發時鐘特徵 / 移交中樞
    GOVERNANCE_PURGE --> SYNC_INGRESS: ZDR 物理銷毀 0.00MB 驗收，等待下一週期
    
    CLOCK_FREEZE --> PTP_INIT: FTTI <= 50ms 重新對時或切入本地單調計時器

```

### 圖四：安全邊界、顯存熔斷與排版隔離防衛圖 (graph LR)

```mermaid
   graph LR
    subgraph VRAM_Ceiling["顯存天花板監控 (VRAMGuard)"]
        V1["軟告警線: <= 45.0 GiB (90%)<br/>觸發歷史對時封包記憶體清理"]
        V2["硬熔斷線: > 50.0 GiB (100%)<br/>硬性阻斷新時間戳分配，保護堆疊"]
    end

    subgraph Clock_Boundaries["時鐘物理邊界約束"]
        C1["時鐘漂移容差: skew <= 2.0 ms"]
        C2["單次調節步進: max_slew_rate <= 500 ppm"]
        C3["報文逾時上限: timeout <= 10.0 ms"]
        C4["硬體時間戳解析度: resolution <= 10 ns"]
    end

    subgraph Protective_Actions["防禦處置動作"]
        P1["1.35x 剛性頻率阻尼微調 (Slew Control)"]
        P2["CLOCK_FREEZE 時鐘凍結與降級單調計時器"]
        P3["ZDR 雙重覆寫 (0xAA -> 0x00) 0.00MB 清毀"]
        P4["WORM 審計: SHA-256 校準收執存證"]
    end

    Clock_Boundaries --> Protective_Actions
    VRAM_Ceiling --> Protective_Actions

```
 ---


### 表一：系統資源調配、臨界邊界與防禦矩陣表

| 階段別 (Phase) | 核心監控指標與變數合約 | 標稱標準規格 (Nominal) | 臨界超標門檻 (Critical Limit) | 自動防禦處置動作 (Action) | Fallback 逃生路徑 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress**<br/>報文時間戳接收 | **時間戳報文接收延遲**<br/>(`ingress_latency_ms`) | <= 0.10 ms | **> 0.50 ms**<br/>(封包佇列堆積) | 丟棄逾時時間戳，標記本輪對齊無效，避免污染濾波器。 | 沿用前一週期外推時鐘 |
| **Phase 1: Ingress**<br/>封包完整性校驗 | **報文校驗和校驗碼**<br/>(`ptp_packet_crc`) | CRC64 匹配一致 | **校驗失敗 / 欄位損毀**<br/>(惡意注入或位元翻轉) | 立即拒絕該封包，拋出 PtpFrameCorruptError 並記錄日誌。 | 請求重發並記錄安全審計 |
| **Phase 2: Staging**<br/>顯存安全天花板 | **時鐘快取顯存水位**<br/>(`vram_peak_gb`) | <= 45.0 GiB | **> 50.0 GiB**<br/>(觸發顯存暴走硬牆) | 觸發看門狗熔斷，強制拒絕分配新緩衝區，執行即時回收。 | 切入微核心無緩衝模式 |
| **Phase 3: Compute**<br/>時鐘漂移頻率阻尼 | **卡爾曼時鐘漂移偏差**<br/>(`clock_skew_ms`) | skew <= 0.50 ms | **0.50ms < skew <= 2.0ms**<br/>(晶振溫飄微偏移) | 啟動自適應剛性阻尼，施加 **1.35x 頻率衰減** 平滑微調時鐘。 | 平滑微調不中斷主循環 |
| **Phase 3: Compute**<br/>時鐘失步抱閘鎖死 | **連續漂移超標計數**<br/>(`skew_breach_count`) | 連續超標 < 3 週期 | **skew > 2.0ms 連續 3 週期**<br/>(時鐘硬同步破裂) | 觸發 CLOCK_FREEZE 抱閘鎖死，中斷跨節點運算，下發安全停機。 | 退回本地單調計時器 (Monotonic Clock) |
| **Phase 4: Governance**<br/>記憶體物理銷毀 | **ZDR 時鐘暫存殘留**<br/>(`zdr_residual_quota`) | 0.00 MB<br/>(`ref is None`) | **> 0.00 MB**<br/>(`ref is not None`) | 執行雙重覆寫 (0xAA -> 0x00) 原地置零，強制 gc.collect() 銷毀。 | 觸發硬性 Assert 阻斷進程 |
| **Phase 4: Governance**<br/>審計合法性驗證 | **WORM 存證簽章**<br/>(`sha256_audit_seal`) | SHA-256 雜湊有效 | 雜湊校驗不符 / 分叉 | 阻斷時鐘標籤對外分發，簽發 WORM 事故日誌，通報海關拒簽。 | 凍結時鐘對齊輸出 |

```