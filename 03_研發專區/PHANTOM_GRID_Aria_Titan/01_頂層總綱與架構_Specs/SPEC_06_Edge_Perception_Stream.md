# PHANToM GRID :: SPEC_06_Edge_Perception_Stream (PG-MOD-06-STREAM)
## 泰坦邊緣多模態感知資料流與微秒級時間戳同步微內核白皮書

- **模組代號**：PG-MOD-06-STREAM (MOD-06)
- **內部標記**：SPEC_06_Edge_Perception_Stream
- **專案基準**：`G:\我的雲端硬碟\260803_opencode\03_研發專區\PHANTOM_GRID_Aria_Titan\`
- **四圖一表藍圖抽屜**：`docs/blueprints/SPEC_06_Edge_Perception/`
- **安全等級**：ISO 26262 ASIL-D 零容錯 / 容錯時間間隔 FTTI <= 50ms
- **時鐘同調**：IEEE 1588v2 PTP 納秒級對時 / 時鐘溫飄 Skew <= 1.5ms
- **物理銷毀**：0.00 MB ZDR 雙程位元置零 (0xAA -> 0x00)
- **法定落款**：[ RATIFIED & CO-SIGNED BY: 🎖️ COMMANDER JACK HU ✕ 👩‍💼 EXECUTIVE SECRETARY XIAOMI ]

---

### 📁 模組實體檔案結構樹狀圖 (方案 A: 架構抽屜宣告)

```plaintext
G:\我的雲端硬碟\260803_opencode\03_研發專區\PHANTOM_GRID_Aria_Titan\
│
├── 00_System\Standards\
│   └── GLOBAL_ELEMENTS_REGISTRY.md                     # 全域主真理源大總表指針
│
├── 01_頂層總綱與架構_Specs\
│   ├── docs\blueprints\SPEC_06_Edge_Perception\        # 📐 專屬獨立圖紙抽屜 (防覆蓋)
│   │   ├── fig1_stream_topology.mmd                    # 【圖一】獨立拓撲圖原始碼
│   │   ├── fig2_stream_sequence.mmd                    # 【圖二】獨立時序圖原始碼
│   │   ├── fig3_stream_state_machine.mmd               # 【圖三】獨立狀態機原始碼
│   │   ├── fig4_stream_safety_gate.mmd                 # 【圖四】獨立安全防護原始碼
│   │   └── table1_stream_defense_matrix.csv            # 【表一】獨立 CSV 防禦矩陣
│   └── SPEC_06_Edge_Perception_Stream.md               # [本檔案] 白皮書母本 (SSOT)
│
└── 04_功能模組庫_Level2_Modules\edge_perception\
    ├── __init__.py                                     # 導出感知流介面
    ├── stream_spec.py                                  # 軌道 B: 契約常數、時鐘抖動門禁與幀格式
    ├── stream_runner.py                                # 軌道 A: 四階段狀態機、環形緩衝與 ZDR 銷毀
    ├── test_stream_closure.py                          # Step 3: 三大閉環整合驗收測試
    └── run_stream_test_task.py                         # Step 4: 雙場景黑盒極限驗收與鋼印簽發

```

### 圖一：系統總體架構與拓撲圖 (graph TD)

```mermaid
   graph TD
    subgraph L0_Sensor_Ingress["[L0: 邊緣傳感器多源輸入流]"]
        LiDAR_Stream["3D 激光雷達點雲流<br/>(10Hz / 128線 零拷貝共享內存)"]
        Camera_Stream["4K 雙目立體相機視覺流<br/>(60FPS NV12 硬件解碼)"]
        IMU_PTP_Stream["高頻 IMU 慣導感知流<br/>(1kHz IEEE 1588v2 PTP 標記)"]
    end

    subgraph L1_Alignment_Engine["[L1: 時間戳硬同調與空間投影核]"]
        PTP_Time_Gate["PTP 時鐘門禁哨兵<br/>(Skew <= 1.5ms 硬性對齊)"]
        Spatial_Extrinsic["外參標定與動態去畸變<br/>(SE3 剛體變換矩陣)"]
        Ring_Buffer_Pool["環形無鎖暫存池 (Ring-Buffer)<br/>(64 幀 O(1) 循環快取)"]
    end

    subgraph L2_Downstream_Routing["[L2: 特徵分發與中樞中繼]"]
        Nexus_Dispatch["PG-NEXUS-CORE (MOD-13)<br/>中央編排大腦微秒分發"]
        Critic_Observer["MOD-04 物理 Critic<br/>幾何連續性即時核驗"]
        MCP_Sensor_Tool["MOD-05 具身 MCP<br/>tool_read_sensor 工具流"]
    end

    subgraph L3_Governance["[L3: 物理銷毀與防偽存證金庫]"]
        ZDR_Purge["ZDR 雙重位元覆寫 (0xAA -> 0x00)"]
        WeakRef_Gate["弱引用斷言 (assert weakref is None)"]
        WORM_Vault["WORM-STREAM SHA-256 存證鋼印"]
    end

    LiDAR_Stream --> PTP_Time_Gate
    Camera_Stream --> PTP_Time_Gate
    IMU_PTP_Stream --> PTP_Time_Gate

    PTP_Time_Gate --> Spatial_Extrinsic
    Spatial_Extrinsic --> Ring_Buffer_Pool

    Ring_Buffer_Pool --> Nexus_Dispatch
    Ring_Buffer_Pool --> Critic_Observer
    Ring_Buffer_Pool --> MCP_Sensor_Tool

    Ring_Buffer_Pool --> ZDR_Purge
    ZDR_Purge --> WeakRef_Gate
    WeakRef_Gate --> WORM_Vault

```

### 圖二：全生命週期時序圖 (sequenceDiagram)

```mermaid
   sequenceDiagram
    autonumber
    actor Sensor as 邊緣傳感器陣列 (LiDAR / Camera / IMU)
    participant Ingress as 感知接收閘道 (stream_runner)
    participant Clock as IEEE 1588v2 PTP 同步鐘
    participant Buffer as 環形無鎖暫存池 (RingBuffer)
    participant Brain as 泰坦中樞大腦 (Nexus Orchestrator)
    participant ZDR as ZDR 物理銷毀引擎
    participant WORM as WORM 存證金庫

    Sensor->>Ingress: 1. 推送原始傳感器數據幀 (Raw Sensor Packet)
    Ingress->>Clock: 2. 獲取高精時鐘對齊基準
    Clock-->>Ingress: 3. 返回納秒時間戳 (Skew 計量)

    activate Ingress
    alt 時鐘對齊正常 (Skew <= 1.5ms)
        Ingress->>Buffer: 4A. 寫入環形無鎖暫存池 (Zero-Copy Enqueue)
        Buffer-->>Brain: 5A. 廣播對齊特徵張量 (Aligned Frame Batch)
    else 時鐘溫飄抖動 (1.5ms < Skew <= 3.0ms)
        Ingress->>Buffer: 4B. 注入線性插值時間補償 (Linear Interp Damping)
        Buffer-->>Brain: 5B. 標註 DEGRADED 降級警告特徵流
    else 時鐘失步或傳感器斷流 (Skew > 3.0ms 或逾時)
        Ingress->>Brain: 4C. 觸發 ASIL-D 硬熔斷抱閘 (E-STOP=True)
    end
    deactivate Ingress

    Brain->>ZDR: 6. 幀週期結束，銷毀過期感知環形緩衝
    activate ZDR
    ZDR->>ZDR: 7. 雙重位元覆寫 (0xAA -> 0x00)，驗證 weakref is None
    ZDR-->>Brain: 8. 簽發 0.00 MB 零殘留銷毀回執
    deactivate ZDR

    Brain->>WORM: 9. 提交感知時空同步決策鏈
    activate WORM
    WORM->>WORM: 10. 簽署 SHA-256 數位鋼印
    WORM-->>Brain: 11. 返回 PG-RECEIPT-STREAM 權威收執碼
    deactivate WORM

```

### 圖三：ASIL-D 確定性調度狀態機與熔斷轉移圖 (stateDiagram-v2)

```mermaid
   stateDiagram-v2
    [*] --> STREAM_STANDBY: 系統初始化 / 環形隊列預分配 / PTP 對時

    STREAM_STANDBY --> INGRESS_STREAMING: 傳感器數據流裝載
    
    state INGRESS_STREAMING {
        [*] --> CheckSkew: 計算 PTP 時鐘溫飄 Skew
        CheckSkew --> AlignmentNormal: Skew <= 1.5ms (高精對齊)
        CheckSkew --> TimeInterpDamped: 1.5ms < Skew <= 3.0ms (抖動補償)
        CheckSkew --> ClockDesyncTrip: Skew > 3.0ms (失步熔斷)
    }

    INGRESS_STREAMING --> STREAM_NOMINAL: 對齊完畢，微秒級廣播
    INGRESS_STREAMING --> DAMPED_DEGRADED: 觸發時間插值阻尼
    INGRESS_STREAMING --> EMERGENCY_TRIPPED: 時鐘失步或傳感器硬體故障

    state DAMPED_DEGRADED {
        [*] --> InterpolateFrame: 動態時空插值重對齊
        InterpolateFrame --> MonitorJitter: 追蹤連續 3 幀抖動情況
    }

    DAMPED_DEGRADED --> STREAM_NOMINAL: 時鐘重新收斂 (Skew <= 1.5ms)
    DAMPED_DEGRADED --> EMERGENCY_TRIPPED: 連續 3 幀未收斂，升級熔斷

    state EMERGENCY_TRIPPED {
        [*] --> TripESTOP: 啟動電子安全抱閘 (E-STOP=True)
        TripESTOP --> IsolateSensor: 隔離故障傳感器通道
    }

    STREAM_NOMINAL --> ZDR_GOVERNANCE: 週期正常結算
    DAMPED_DEGRADED --> ZDR_GOVERNANCE: 降級補償結算
    EMERGENCY_TRIPPED --> ZDR_GOVERNANCE: 故障抱閘處置結算

    state ZDR_GOVERNANCE {
        [*] --> BitwiseScrub: 雙程物理覆寫 (0xAA -> 0x00)
        BitwiseScrub --> AssertZeroResidual: assert weakref is None (0.00MB)
        AssertZeroResidual --> SealSHA256: 簽署 WORM-STREAM 數位鋼印
    }

    ZDR_GOVERNANCE --> STREAM_STANDBY: 推進至下一感知處理週期

```

### 圖四：全域安全邊界與多層級防禦隔離圖 (graph LR)

```mermaid
   graph LR
    subgraph Rigid_Hard_Ceilings["[剛性物理硬邊界 (Hard Ceilings)]"]
        HC1["PTP 時鐘最大容忍溫飄: Skew <= 1.5 ms"]
        HC2["感知吞吐環形隊列延遲: Latency <= 2.0 ms"]
        HC3["車規容錯時間間隔: FTTI <= 50.0 ms"]
        HC4["傳感器斷流丟包容忍度: 嚴格 0 幀丟失"]
        HC5["記憶體物理殘留容忍: 嚴格 0.00 MB"]
    end

    subgraph Defense_Mechanisms["[自適應防禦處置機制 (Defenses)]"]
        DM1["IEEE 1588v2 納秒級硬標籤動態濾波"]
        DM2["無鎖環形零拷貝共享暫存池 (Zero-Alloc)"]
        DM3["連續 3 幀溫飄插值平滑與降級保護"]
        DM4["E-STOP 電子硬抱閘與感知隔離斷路器"]
        DM5["0xAA -> 0x00 雙重覆寫物理置零 (ZDR Purge)"]
    end

    subgraph Audit_Mastering["[權威存證與審計金庫 (Vault)]"]
        AM1["WORM-STREAM-SHA256 不可篡改數位指紋"]
        AM2["多源感知對齊決策鏈審計日誌"]
        AM3["PG-RECEIPT-STREAM 官方審計收執鋼印"]
    end

    HC1 --> DM1
    HC2 --> DM2
    HC3 --> DM4
    HC4 --> DM3
    HC5 --> DM5

    DM1 --> AM2
    DM2 --> AM2
    DM3 --> AM1
    DM4 --> AM1
    DM5 --> AM3

```

---

### 表一：泰坦邊緣感知資料流資源調配與臨界防禦矩陣表

| 階段別 (Phase) | 核心監測指標與合約變數 | 正常標稱規格 (Nominal) | 臨界超標門檻 (Critical Limit) | 自動防禦處置動作 (Action) | Fallback 逃生路徑 (Fallback Protocol) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress**<br/>時鐘同調與時間戳核驗 | **PTP 時鐘偏差計量**<br/>(`ptp_clock_skew_ms`) | <= 0.8 ms (精準同步) | **> 1.5 ms**<br/>(時鐘溫飄嚴重) | 啟動動態時空插值重採樣補償。 | 降級為本地最後已知時鐘基準 |
| **Phase 1: Ingress**<br/>幀同步間隔監控 | **傳感器幀間隔抖動**<br/>(`sensor_frame_jitter_ms`) | <= 1.0 ms (穩定發送) | **> 3.0 ms**<br/>(總線壅塞或傳感器掉幀) | 動態調整環形緩衝讀取指針，消除延時。 | 啟用前一幀外推預測模型 |
| **Phase 2: Staging**<br/>隊列吞吐延遲 | **環形緩衝排隊時延**<br/>(`ring_buffer_latency_ms`) | <= 0.5 ms (微秒轉發) | **> 2.0 ms**<br/>(緩衝積壓) | 拋棄過期歷史特徵幀，保持最新時間窗。 | 重置無鎖隊列讀寫指針 |
| **Phase 3: Compute**<br/>空間幾何連續性核驗 | **特徵點雲空間殘差**<br/>(`pointcloud_residual_e`) | e <= 0.05 (標稱連續) | **0.05 < e <= 0.12**<br/>(幾何突變抖動) | 注入 1.35x 剛性空間阻尼平滑位姿更新。 | 採用滑動平均濾波 |
| **Phase 3: Compute**<br/>車規級硬熔斷抱閘 | **感知中斷容錯間隔**<br/>(`stream_ftti_latency_ms`) | <= 15.0 ms (即時流轉) | **> 50.0 ms**<br/>(超出 ASIL-D 容錯上限) | 觸發硬熔斷抱閘 (E-STOP=True)，煞車鎖死。 | 鎖死驅動，切入安全停車態 |
| **Phase 4: Governance**<br/>物理銷毀與零殘留 | **隊列緩衝區記憶體殘留**<br/>(`stream_buffer_residual_mb`) | 0.00 MB (`weakref is None`) | **> 0.00 MB**<br/>(記憶體洩漏或指針殘留) | 執行 0xAA -> 0x00 雙重覆寫清零強制 GC。 | 拋出 CRITICAL 終止進程 |
| **Phase 4: Governance**<br/>不可篡改審計存證 | **感知時序鏈 SHA-256**<br/>(`stream_worm_audit_hash`) | 簽章通過且寫入 WORM 庫 | 外部篡改或指紋不符 | 鎖死控制器匯流排，簽發違規日誌並拒絕派發。 | 終止通訊並觸發告警自毀 |