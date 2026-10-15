# PHANToM Grid 技術白皮書：邊緣具身感知資料流與零拷貝環形快取 (PG-MOD-06-PERCEPTION)

**模組代號**：PG-MOD-06-PERCEPTION
**架構階層**：04_功能模組庫_Level2_Modules/edge_perception_stream/
**上游依賴**：4d-spatiotemporal-anchor (SPEC_01), rust_sram_bridge (SPEC_18), dual_stream_ptp_aligner (SPEC_17)
**下游介面**：embodied-mcp-connector (SPEC_05), nexus_master_brain (SPEC_13)
**規範版本**：v2.6.0-phantom-titan
**安全等級**：ISO 26262 ASIL-D 確定性感知管線 / FTTI <= 50ms / ZDR 0.00MB
**法定落款**：[ RATIFIED & CO-SIGNED BY: 🎖️ COMMANDER JACK HU ✕ 👩‍💼 EXECUTIVE SECRETARY XIAOMI ]

---

### 📁 模組實體檔案結構樹狀圖 (方案 A: 架構抽屜宣告)

```text
PHANTOM_GRID_Aria_Titan\
├── 01_頂層總綱與架構_Specs\
│   └── SPEC_06_Edge_Perception_Stream.md        # [本檔案] 邊緣感知四圖一表架構白皮書
├── 02_基底元素庫_Level0_Elements\
│   └── perception_ring_buffer.py                # Level 0: 零拷貝環形點雲/影像張量快取
├── 03_原子小配件_Level1_Parts\
│   └── ptp_stream_demux.py                      # Level 1: gPTP 納秒級時鐘標籤多路解複用器
├── 04_功能模組庫_Level2_Modules\
│   └── edge_perception_stream\
│       ├── __init__.py                          # 模組外放入口
│       ├── perception_spec.py                   # Level 2 軌道 B: 協定規格、資料契約與常數
│       ├── perception_runner.py                 # Level 2 軌道 A: 四階段狀態機與 1.35x 剛性阻尼
│       └── test_closure.py                      # Level 2: 三大工程閉環單元測試
└── 07_混沌門禁驗收_Level5_Tests\
    └── test_perception_e2e_isolation.py        # Level 5: 雙場景 1,500 次混沌壓測與 ZDR 銷毀驗收


```

### 圖一：系統總體架構與拓撲圖 (graph TD)

```mermaid
   graph TD
    Sensor_Ingress["📡 邊緣感測器陣列 (4K Camera / 128-Beam LiDAR)"] --> Demux["⚡ Level 1: PTP 時鐘解複用器 (ptp_stream_demux.py)"]
    
    subgraph VRAMGuard["Global VRAMGuard Ceiling (50.0 GiB)"]
        Demux -->|"VRAM < 45GB Nominal"| Buffer["🧪 Level 0: 零拷貝環形快取 (perception_ring_buffer.py)"]
        Demux -->|"> 50GB Alert"| CircuitTrip["Hard Circuit Breaker (拒絕幀輸入 & 降採樣)"]
    end

    subgraph CoreEngine["PG-MOD-06 感知雙軌引擎 (Level 2)"]
        Buffer --> SpecB["📜 軌道 B: 感知協定規格契約 (perception_spec.py)"]
        SpecB --> RunnerA["⚙️ 軌道 A: 四階段狀態機執行器 (perception_runner.py)"]
        RunnerA --> GeodesicFilter["📐 測地曲率與對極幾何融合過濾器 (Epipolar Drift e <= 0.08)"]
    end

    GeodesicFilter --> Orchestrator["🧠 Level 3: 泰坦中樞大腦 (SPEC_13)"]
    GeodesicFilter --> MCP["🔌 Level 2: 具身 MCP 連接器 (SPEC_05)"]
    
    subgraph GovernanceChain["Phase 4: 治理與 ZDR 物理銷毀"]
        RunnerA --> MemoryPurge["🔒 ZDR: 雙重覆寫置零 (0xAA -> 0x00) & gc.collect()"]
        MemoryPurge --> AuditProof["📜 WORM: SHA-256 狀態指紋與 PG-RECEIPT-06 簽發"]
    end

```

### 圖二：全生命週期時序互動流向圖 (sequenceDiagram)

```mermaid
   sequenceDiagram
    autonumber
    actor Sensor as 📡 邊緣感測器端
    participant Demux as ⚡ PTP 時鐘解複用
    participant Runner as ⚙️ 感知狀態機 (Runner A)
    participant RustBridge as 🦀 Rust SRAM Bridge (SPEC_18)
    participant FSM as 🧠 泰坦中樞大腦 (SPEC_13)
    participant ZDR as 🔒 ZDR 物理銷毀引擎

    Sensor->>Demux: 注入影像/點雲資料幀 (Timestamp: T0, Payload <= 64KB)
    Demux->>Runner: 檢驗時間標籤偏差 (|T0 - PTP_REF| <= 2.0ms)
    alt 時間戳偏差 > 2.0ms (時鐘失步)
        Runner->>Runner: 觸發時鐘漂移熔斷 (Drop Frame & 切入單調計時器)
    else 時間戳正常且 CRC 通過
        Runner->>RustBridge: 零拷貝傳遞張量指標 (Zero-Copy Pointer)
        RustBridge->>RustBridge: SIMD 四元數坐標變換 + 對極線幾何投影
        RustBridge-->>Runner: 返回對極幾何殘差指標 epipolar_drift_e
        alt 0.08 < epipolar_drift_e <= 0.15 (幾何微漂移)
            Runner->>Runner: 狀態機躍遷 DAMPED_WARNING (啟用 1.35x 剛性阻尼抑制)
        else epipolar_drift_e > 0.15 連續 3 幀 (幾何破裂)
            Runner->>Runner: 觸發 ANCHOR_FREEZE 抱閘鎖死 (FTTI <= 50ms 安全停機)
        else epipolar_drift_e <= 0.08 (標稱正常)
            Runner->>Runner: 維持 NOMINAL_RUNNING (1.0x 標稱跟隨)
        end
        Runner->>FSM: 跨模組移交標準化感知特徵張量 (Latency <= 0.50ms)
    end
    Runner->>ZDR: 觸發中介暫存區物理清毀
    ZDR->>ZDR: 執行 (0xAA -> 0x00) 雙重置零並斷言 weakref is None
    ZDR-->>Runner: 確認記憶體殘留嚴格等於 0.000000 MB

```

### 圖三：ASIL-D 確定性感知狀態機躍遷圖 (stateDiagram-v2)

```mermaid
   stateDiagram-v2
    [*] --> STANDBY: 系統通電初始化 / 靜態環形池預分配
    STANDBY --> INGRESS: 偵測到感測器流輸入 (Capture <= 0.20ms)
    
    INGRESS --> COMPUTING: PTP 偏差 <= 2.0ms 且 CRC 校驗通過
    INGRESS --> FAULT_LOCK: 時鐘漂移 > 2.0ms 或 Payload > 64KB 損毀
    
    COMPUTING --> DAMPED_COMPUTE: 對極漂移 0.08 < e <= 0.15 (觸發 1.35x 剛性阻尼)
    DAMPED_COMPUTE --> AUDIT_GATE: 幾何融合平滑收斂完成
    COMPUTING --> AUDIT_GATE: 標稱特徵萃取完成 (e <= 0.08, 1.0x 阻尼)
    
    COMPUTING --> FAULT_LOCK: e > 0.15 連續 3 幀 (ANCHOR_FREEZE 抱閘鎖死)
    
    AUDIT_GATE --> DISPATCHED: ZDR 物理覆寫清零完畢 (殘留 0.00MB)
    AUDIT_GATE --> FAULT_LOCK: 記憶體洩漏 > 0.00MB 或 SHA-256 簽章分叉
    
    DISPATCHED --> STANDBY: 幀生命週期交付結束，等待下一幀
    FAULT_LOCK --> STANDBY: FTTI <= 50ms 原地復歸或切入安全停車 Safe-State
    
```

### 圖四：安全邊界、顯存熔斷與排版隔離防衛圖 (graph LR)

```mermaid
   graph LR
    subgraph VRAM_Ceiling["顯存邊界隔離 (VRAMGuard)"]
        V1["軟警戒線: 45.0 GiB (90%)<br/>觸發環形緩衝區垃圾回收"]
        V2["硬熔斷線: 50.0 GiB (100%)<br/>硬性拒絕 Ingress 並啟動降採樣"]
    end

    subgraph Numerical_Boundary["數值防護合約"]
        N1["四元數容差: ||q|| - 1.0 <= 1e-4 正交流形"]
        N2["單幀負載門檻: Payload <= 64 KB"]
        N3["對極殘差指標: e <= 0.08 (警戒線 0.15)"]
        N4["時鐘同步偏差: clock_skew <= 2.0 ms"]
    end

    subgraph Isolation_Action["隔離執行動作"]
        A1["1.35x 自適應剛性阻尼抑制抖動"]
        A2["Anchor Freeze 凍結上一幀安全緩衝區"]
        A3["ZDR 物理銷毀: zero_() 原地置零 0.00MB"]
        A4["WORM 審計: SHA-256 不可篡改收執簽章"]
    end

    Numerical_Boundary --> Isolation_Action
    VRAM_Ceiling --> Isolation_Action

```

---

### 表一：系統資源調配、臨界邊界與防禦矩陣表

| 階段別 (Phase) | 核心監控指標與變數合約 | 標稱標準規格 (Nominal) | 臨界超標門檻 (Critical Limit) | 自動防禦處置動作 (Action) | Fallback 逃生路徑 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress**<br/>感測器資料進港 | **感測幀擷取延遲**<br/>(`capture_latency_ms`) | <= 0.20 ms | **> 0.50 ms**<br/>(資料流阻塞滯後) | 丟棄該逾時殘幀，啟用前一有效幀前饋外推，避免阻塞主循環。 | 切入慣導航位推算 (Dead Reckoning) |
| **Phase 1: Ingress**<br/>時空同步門禁 | **PTP 時鐘偏差**<br/>(`clock_skew_ms`) | <= 0.50 ms | **> 2.00 ms**<br/>(感測器失去硬時鐘同步) | 標記時間戳不可信，強制切換至軟體濾波同步時鐘。 | 退回本地單調計時器 (Monotonic Clock) |
| **Phase 2: Staging**<br/>顯存安全天花板 | **點雲運算顯存水位**<br/>(`vram_peak_gb`) | <= 45.0 GiB | **> 50.0 GiB**<br/>(觸發顯存防暴走硬牆) | 觸發顯存看門狗熔斷，強制縮減點雲採樣解析度 (Downsample)。 | 降級為稀疏關鍵點雲模式 |
| **Phase 3: Compute**<br/>幾何漂移與阻尼 | **對極幾何殘差指標**<br/>(`epipolar_drift_e`) | e <= 0.08 | **0.08 < e <= 0.15**<br/>(外觀與幾何產生微漂移) | 啟動自適應剛性阻尼，強制施加 **1.35x 阻尼衰減** 縮小位置更動。 | 具身終端平滑限速 |
| **Phase 3: Compute**<br/>幾何破裂抱閘 | **連續嚴重幾何發散**<br/>(`drift_breach_count`) | 連續超標 < 3 幀 | **e > 0.15 連續 3 幀**<br/>(幾何特徵崩解) | 觸發 ANCHOR_FREEZE 抱閘鎖死，中斷位姿推進，下發安全停機。 | 切入 ASIL-D 安全原地煞停模式 |
| **Phase 4: Governance**<br/>記憶體物理銷毀 | **ZDR 中介緩衝殘留**<br/>(`zdr_residual_quota`) | 0.00 MB<br/>(`ref is None`) | **> 0.00 MB**<br/>(`ref is not None`) | 執行雙重覆寫 (0xAA -> 0x00) 原地置零，強制 `gc.collect()` 銷毀。 | 觸發硬性 Assert 阻斷進程 |
| **Phase 4: Governance**<br/>審計合法性驗證 | **WORM 存證簽章**<br/>(`sha256_audit_seal`) | SHA-256 雜湊有效 | 雜湊校驗不符 / 分叉 | 阻斷特徵交付，簽發 WORM 事故存證日誌，通報海關拒簽。 | 凍結輸出並切入審計模式 |