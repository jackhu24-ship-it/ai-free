# PHANToM Grid 技術白皮書：edge-embodied-perception
**模組代號** : PG-MOD-06-EEP
**架構階層** : 03_原子小配件_Level1_Parts / 01_頂層總綱與架構_Specs
**上游依賴** : dynamic-physics-critic (PG-MOD-04), embodied-mcp-connector (PG-MOD-05)
**下游介面** : 具身關節執行器 (Robot Actuators) / 邊緣終端即時反饋環
**規範版本** : v2.4.0-phantom
### 📁 模組實體檔案結構樹狀圖 (方案 A: 架構抽屜宣告)

```text
PHANTOM_GRID_Aria_Titan\
├── 01_頂層總綱與架構_Specs\
│   └── SPEC_06_Edge_Sensor_Feeder.md         # [本檔案] 邊緣感知資料流四圖一表白皮書
├── 04_功能模組庫_Level2_Modules\
│   └── edge_perception\
│       ├── edge_spec.py                      # Level 2 軌道 B: 邊緣資料模型與感測器環形緩衝規格
│       ├── edge_runner.py                    # Level 2 軌道 A: 四階段狀態機與 1.35x 阻尼平滑引擎
│       ├── test_edge_closure.py              # Level 2: 三大閉環驗證 (協議數學/邊界安全/ZDR審計)
│       └── run_test_task.py                  # Level 2: 端到端雙場景黑盒極限驗收 (1,000 幀壓測)

```

### 圖一：系統總體架構與拓撲圖 (`graph TD`)

```mermaid
   graph TD
    subgraph Edge_Sensors["[前端具身硬體感知群]"]
        LiDAR["固態光達 (LiDAR Point Cloud)"]
        Cam_Stereo["雙目立體相機 (Stereo Camera Stream)"]
        IMU_PTP["車載 IMU 慣導 (gPTP 時鐘對齊)"]
    end

    subgraph ZeroCopy_Ingress["[Level 2 Phase 1: 零拷貝環形緩衝池]"]
        Lockless_Ring["無鎖共享記憶體 RingBuffer<br/>(容量: 1024 幀 / 延遲 <= 0.5ms)"]
        PTP_Gate["時空同步檢驗海關<br/>(Skew <= 2.0ms 門禁)"]
    end

    subgraph Damping_Pipeline["[Level 2 Phase 2/3: 剛性幾何仲裁管線]"]
        VRAM_Guard["顯存水位哨兵 (VRAM <= 50.0 GiB)"]
        Rigid_Damping["對極幾何動態阻尼器<br/>(e > 0.08 ➔ 強制 1.35x 剛性抑制)"]
    end

    subgraph Outbound_Nexus["[Level 3: 交付中樞大腦]"]
        Brain["Nexus Master Brain (SPEC_13)"]
        Blackbox["Flight Recorder (SPEC_19)"]
    end

    subgraph Governance["[Level 4: ZDR 物理銷毀]"]
        ZDR_Erase["bytearray 原地覆寫清零 (.zero_())"]
        Audit_Seal["SHA-256 數位收執鋼印"]
    end

    LiDAR --> Lockless_Ring
    Cam_Stereo --> Lockless_Ring
    IMU_PTP --> PTP_Gate
    Lockless_Ring --> PTP_Gate
    PTP_Gate --> VRAM_Guard
    VRAM_Guard --> Rigid_Damping
    Rigid_Damping --> Brain
    Rigid_Damping --> Blackbox
    Brain --> ZDR_Erase
    ZDR_Erase --> Audit_Seal
```

### 圖二：全生命週期時序互動流向圖 (Full Lifecycle Sequence)

```mermaid
   sequenceDiagram
    autonumber
    actor Sensor as 邊緣感測器陣列 (LiDAR/Cam)
    participant RBUF as 零拷貝 RingBuffer (edge_spec)
    participant RRUN as 感知調度外殼 (edge_runner)
    participant RDAMP as 幾何阻尼仲裁核心
    participant RZDR as ZDR 物理審計監控

    Sensor->>RBUF: 注入高頻點雲與視覺幀 (DMA 零拷貝)
    RBUF->>RRUN: 讀取最新時空對齊幀
    RRUN->>RRUN: Phase 1: 檢驗輸入延遲 (Check <= 0.5ms)
    
    alt 輸入延遲超標 (> 0.5ms)
        RRUN-->>Sensor: 標記丟包警告並觸發平滑追幀
    else 時延合格
        RRUN->>RDAMP: Phase 2/3: 傳遞張量並計算對極漂移 e
        alt 幾何穩定 (e <= 0.08)
            RDAMP->>RDAMP: 標稱傳遞 (阻尼係數 = 1.0x)
        else 姿態微漂移 (0.08 < e <= 0.15)
            RDAMP->>RDAMP: 強制介入 1.35x 剛性阻尼平滑！
        else 姿態嚴重發散 (e > 0.15 連續 3 幀)
            RDAMP->>RDAMP: 觸發 ANCHOR_FREEZE 抱閘熔斷
        end
        RDAMP->>RZDR: Phase 4: 觸發中介特徵原地置零
        RZDR->>RZDR: 驗證 weakref 清零 (殘留 == 0.00 MB)
        RZDR-->>RRUN: 簽發 ASIL-D 通關收執
        RRUN-->>Sensor: 交付乾淨特徵至中樞大腦
    end

```

### 圖三：動態數值與阻尼狀態轉移圖 (Dynamic Numerical Damping State Machine)

```mermaid  
   stateDiagram-v2
    [*] --> STANDBY: 環形緩衝池初始化 (Capacity=1024)
    
    STANDBY --> INGRESS: 接收 DMA 感測器串流
    INGRESS --> LATENCY_BREACH: 擷取時延 > 0.5ms
    LATENCY_BREACH --> HARD_BRAKE: 觸發感測中斷安全停機
    
    INGRESS --> STAGING: 延遲合格 <= 0.5ms
    STAGING --> VRAM_TRIP: 顯存 > 50.0 GiB
    VRAM_TRIP --> HARD_BRAKE: 顯存哨兵硬熔斷
    
    STAGING --> COMPUTING: 顯存合格
    COMPUTING --> NOMINAL_1X: 幾何殘差 e <= 0.08
    COMPUTING --> DAMPED_1_35X: 0.08 < 幾何殘差 e <= 0.15
    COMPUTING --> DIVERGENCE_TRIP: e > 0.15 (連 3 幀)
    
    NOMINAL_1X --> ZDR_PURGE: 進入治理
    DAMPED_1_35X --> ZDR_PURGE: 進入治理
    DIVERGENCE_TRIP --> HARD_BRAKE: 抱閘停機
    
    ZDR_PURGE --> DISPATCHED: 弱引用清零 (0.00MB 殘留)
    DISPATCHED --> STANDBY: 完成本週期循環

```

### 圖四：安全邊界、顯存熔斷與幾何防護隔離圖 (Safety Boundaries & Circuit Breaker)

```mermaid   
   graph LR
    subgraph Sensor_Input_Zone["[外部硬體感知域]"]
        Raw_LiDAR["原始點雲封包 (Raw PCAP)"]
        Raw_Video["雙目相機原始訊號"]
    end

    subgraph Customs_Isolation["[海關記憶體隔離區]"]
        DMA_Ring["零拷貝鎖定記憶體環 (Locked RAM)"]
        Latency_Gate["0.5ms 擷取延遲硬門禁"]
    end

    subgraph Titan_Core_Zone["[泰坦主權計算核心]"]
        VRAM_Ceiling["VRAM <= 50.0 GiB 顯存硬牆"]
        Rigid_Damping_Core["1.35x 剛性幾何阻尼器"]
    end

    subgraph Governance_Vault["[ZDR 物理銷毀審計]"]
        Zero_Purge["原地清零銷毀 (0.00MB 殘留)"]
        SHA_Seal["SHA-256 不可篡改收執鋼印"]
    end

    Raw_LiDAR --> DMA_Ring
    Raw_Video --> DMA_Ring
    DMA_Ring --> Latency_Gate
    Latency_Gate --> VRAM_Ceiling
    VRAM_Ceiling --> Rigid_Damping_Core
    Rigid_Damping_Core --> Zero_Purge
    Zero_Purge --> SHA_Seal

```

---

---

### 表一：系統資源調配、臨界邊界與防禦矩陣表

| 階段別 (Phase) | 核心監測指標與變數 | 標稱標準規格 (Nominal) | 臨界超標門檻 (Critical Limit) | 自動防禦處置動作 (Action) | Fallback 逃生路徑 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress**<br/>感測器資料進港 | **感測幀擷取延遲**<br/>(`capture_latency_ms`) | <= 0.20 ms | **> 0.50 ms**<br/>(資料流阻塞滯後) | 丟棄該逾時殘幀，啟用前一有效幀前饋外推，避免阻塞主循環。 | 切入慣導航位推算 (Dead Reckoning) |
| **Phase 1: Ingress**<br/>時空同步門禁 | **PTP 時鐘偏差**<br/>(`clock_skew_ms`) | <= 0.50 ms | **> 2.00 ms**<br/>(感測器失去硬時鐘同步) | 標記時間戳不可信，強制切換至軟體濾波同步時鐘。 | 退回本地單調計時器 (Monotonic Clock) |
| **Phase 2: Staging**<br/>顯存安全天花板 | **點雲運算顯存水位**<br/>(`vram_peak_gb`) | <= 45.0 GiB | **> 50.0 GiB**<br/>(觸發顯存防暴走硬牆) | 觸發顯存看門狗熔斷，強制縮減點雲採樣解析度 (Downsample)。 | 降級為稀疏關鍵點雲模式 |
| **Phase 3: Compute**<br/>幾何漂移與阻尼 | **對極幾何殘差指標**<br/>(`epipolar_drift_e`) | e <= 0.08 | **0.08 < e <= 0.15**<br/>(外觀與幾何產生微漂移) | 啟動自適應剛性阻尼，強制施加 **1.35x 阻尼衰減** 縮小位置更動。 | 具身終端平滑限速 |
| **Phase 3: Compute**<br/>幾何破裂抱閘 | **連續嚴重幾何發散**<br/>(`drift_breach_count`) | 連續超標 < 3 幀 | **e > 0.15 連續 3 幀**<br/>(幾何特徵崩解) | 觸發 ANCHOR_FREEZE 抱閘鎖死，中斷位姿推進，下發安全停機。 | 切入 ASIL-D 安全原地煞停模式 |
| **Phase 4: Governance**<br/>記憶體物理銷毀 | **ZDR 中介緩衝殘留**<br/>(`zdr_residual_quota`) | 0.00 MB<br/>(`ref is None`) | **> 0.00 MB**<br/>(`ref is not None`) | 執行雙重覆寫 (0xAA -> 0x00) 原地置零，強制 `gc.collect()` 銷毀。 | 觸發硬性 Assert 阻斷進程 |
| **Phase 4: Governance**<br/>審計合法性驗證 | **WORM 存證簽章**<br/>(`sha256_audit_seal`) | SHA-256 雜湊有效 | 雜湊校驗不符 / 分叉 | 阻斷特徵交付，簽發 WORM 事故存證日誌，通報海關拒簽。 | 凍結輸出並切入審計模式 |
