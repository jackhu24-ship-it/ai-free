# PHANToM Grid 技術白皮書：跨模組內部微匯流排與神經整合中樞 (PG-MOD-20-BUS)

**模組代號**：PG-MOD-20-BUS  
**抽屜路徑**：04_功能模組庫_Level2_Modules/integration_bus/  
**上游依賴**：感測器融合與 6DoF 位姿對齊 (SPEC_12), 認知推理引擎 (SPEC_10)  
**下游介面**：中央總裝編排大腦 (SPEC_13), 具身動作控制器 (SPEC_11), ZDR 物理銷毀核  
**規範版本**：v2.6.0-phantom-titan  
**通訊拓撲**：全鏈路五階段異步微總線 (MOD-12 -> MOD-10 -> MOD-09 -> MOD-11 -> ZDR)  
**安全等級**：ISO 26262 ASIL-D 零腦裂數據鎖定 / ZDR 0.00MB 物理清零  
**法定落款**：[ RATIFIED & CO-SIGNED BY: 🎖️ COMMANDER JACK HU ✕ 👩‍💼 EXECUTIVE SECRETARY XIAOMI ]  

---

### 📁 模組實體檔案結構樹狀圖

```text
PHANTOM_GRID_Aria_Titan/
├── 01_頂層總綱與架構_Specs/
│   └── SPEC_20_Integration_Microbus.md             # [本檔案] 內部微匯流排四圖一表技術白皮書
├── 04_功能模組庫_Level2_Modules/
│   └── integration_bus/
│       ├── __init__.py                              # 模組對外導出介面
│       ├── bus_spec.py                              # Level 2 軌道 B: 微總線拓撲契約、鏈路狀態與門禁常數
│       ├── bus_runner.py                            # Level 2 軌道 A: 五階段跨模組調度狀態機與 ZDR 雙程覆寫
│       ├── run_integration_bus.py                  # 歷史快速總線執行驗收入口
│       ├── test_closure.py                          # Step 2: 三大閉環單元測試 (鏈路貫穿/時序背壓/ZDR=0.00MB)
│       └── run_test_task.py                         # Step 3: 任務級黑盒驗收 (端到端五階流轉 / 1,500次混沌)
└── 07_混沌門禁驗收_Level5_Tests/
    └── test_bus_e2e_isolation.py                    # Level 5: 跨模組微總線混沌隔離門禁驗收
```

---

### 圖一：系統總體架構與拓撲圖 (System Topology)

```mermaid
graph TD
    subgraph Stage1_Sensors["[STEP 1: MOD-12 感測融合與 6DoF 對齊]"]
        LidarIMU["光達 / IMU 原始輸入 (Lidar & IMU Feeds)"]
        PoseAlignment["6DoF 絕對空間位姿解析器 (Pose Alignment)"]
        ResidualCheck["殘差檢驗閘門 (e = 0.03 <= 0.08 PASS)"]
    end

    subgraph Stage2_Cognitive["[STEP 2: MOD-10 認知推理與多模態決策]"]
        KGSearch["知識圖譜與環境拓撲檢索 (KG Retrieval)"]
        IntentClassifier["意圖判定器 (SAFE_NAVIGATE_FORWARD)"]
    end

    subgraph Stage3_Orchestrator["[STEP 3: MOD-09 中央編排大腦與 DAG 調度]"]
        DAGScheduler["動態無環 DAG 任務調度器 (DAG Orchestrator)"]
        PriorityQueue["ASIL-D 零動態分配優先級佇列"]
    end

    subgraph Stage4_Embodied["[STEP 4: MOD-11 具身動作控制與逆運動學]"]
        KinematicsSolver["逆運動學求解器 (Inverse Kinematics)"]
        JerkGuard["轉角加速度與 Jerk 檢核 (1.0x 直通伺服)"]
    end

    subgraph Stage5_Governance["[STEP 5: 全鏈路 ZDR 物理銷毀與 WORM 雙簽]"]
        ZDR_Purge["ZDR 緩衝區雙重覆寫 (0xAA -> 0x00, 0.00MB)"]
        SHA256Sign["WORM 司法級防篡改收執印戳"]
    end

    LidarIMU --> PoseAlignment
    PoseAlignment --> ResidualCheck
    ResidualCheck -->|"6DoF Pose Stream"| KGSearch
    KGSearch --> IntentClassifier
    IntentClassifier -->|"Action Intent Token"| DAGScheduler
    DAGScheduler --> PriorityQueue
    PriorityQueue -->|"Validated DAG Task"| KinematicsSolver
    KinematicsSolver --> JerkGuard
    JerkGuard -->|"Servo Command <= 10ms"| ZDR_Purge
    ZDR_Purge --> SHA256Sign
```

---

### 圖二：全生命週期時序圖 (End-to-End Lifecycle Sequence)

```mermaid
sequenceDiagram
    autonumber
    participant MOD12 as 🧭 MOD-12 (感測器融合)
    participant MOD10 as 🧠 MOD-10 (認知推理)
    participant MOD09 as ⚙️ MOD-09 (DAG 調度)
    participant MOD11 as 🦾 MOD-11 (具身動作)
    participant BUS as ⚡ 內部微匯流排 (Bus Runner)
    participant ZDR as 🧹 ZDR 治理中樞

    Note over MOD12,ZDR: [階段 1：感測特徵注入與位姿對齊]
    MOD12->>BUS: 注入 6DoF 位姿封包 (殘差 e=0.03 <= 0.08)
    BUS->>BUS: 驗證封包簽章與時戳新鮮度 (Latency <= 1.0ms)

    Note over MOD12,ZDR: [階段 2：認知圖譜檢索與決策生成]
    BUS->>MOD10: 派發環境幾何資料
    MOD10-->>BUS: 回傳意圖判定 SAFE_NAVIGATE_FORWARD

    Note over MOD12,ZDR: [階段 3：中央無環 DAG 編排]
    BUS->>MOD09: 調用 DAG 任務調度器
    MOD09-->>BUS: 通過無環拓撲校驗，排程完成

    Note over MOD12,ZDR: [階段 4：逆運動學與伺服指令授權]
    BUS->>MOD11: 派發伺服運動學任務
    MOD11-->>BUS: 轉角與 Jerk 檢核通過，1.0x 直通輸出

    Note over MOD12,ZDR: [階段 5：ZDR 物理銷毀與 WORM 雙簽]
    BUS->>ZDR: 觸發緩衝區物理雙重覆寫 (0xAA -> 0x00)
    ZDR-->>BUS: 堆殘留驗證 0.000000 MB
    BUS->>BUS: 頒發權威印戳 PG-RECEIPT-BUS-0x...
```

---

### 圖三：動態數值與五階段狀態機圖 (State Dynamics & Microbus FSM)

```mermaid
stateDiagram-v2
    [*] --> BUS_INIT: 微匯流排冷啟動 / 環形緩衝區分配

    BUS_INIT --> SENSOR_INGRESS_STAGE: 收到 MOD-12 數據
    state SENSOR_INGRESS_STAGE {
        [*] --> CheckResidual
        CheckResidual: 殘差 e <= 0.08 / 延遲 <= 2.0ms
    }

    SENSOR_INGRESS_STAGE --> COGNITIVE_DECISION_STAGE: 位姿檢驗合格
    state COGNITIVE_DECISION_STAGE {
        [*] --> IntentResolve
        IntentResolve: 意圖分類 / 知識圖譜比對
    }

    COGNITIVE_DECISION_STAGE --> DAG_ORCHESTRATION_STAGE: 決策生成
    state DAG_ORCHESTRATION_STAGE {
        [*] --> VerifyAcyclic
        VerifyAcyclic: 無環 DAG 斷言 / 依賴鏈解析
    }

    DAG_ORCHESTRATION_STAGE --> EMBODIED_ACTUATION_STAGE: 調度確立
    state EMBODIED_ACTUATION_STAGE {
        [*] --> JerkSafetyCheck
        JerkSafetyCheck: 轉角與 Jerk <= 容許值 / 伺服使能
    }

    EMBEDDED_FAIL: 任意階段校驗失敗 / 延遲超標
    SENSOR_INGRESS_STAGE --> EMBEDDED_FAIL: 殘差 e > 0.08
    EMBODIED_ACTUATION_STAGE --> EMBEDDED_FAIL: Jerk 超標熔斷

    EMBODIED_ACTUATION_STAGE --> GOVERNANCE_PURGE_STAGE: 伺服完成
    state GOVERNANCE_PURGE_STAGE {
        [*] --> ZdrBitScrub
        ZdrBitScrub: 0xAA 緊隨 0x00 原地覆寫
        ZdrBitScrub: 堆殘留 == 0.00MB / SHA-256 固化
    }

    GOVERNANCE_PURGE_STAGE --> BUS_INIT: 重置等待下一週期
    EMBEDDED_FAIL --> GOVERNANCE_PURGE_STAGE: 異常熔斷保護
```

---

### 圖四：故障注入防禦與極限環時空邊界圖 (Fault Defense & Boundary Phase)

```mermaid
graph LR
    subgraph Microbus_Attacks["[微匯流排異常注入情境]"]
        Attack1["⚡ MOD-12 感測殘差發散 (e > 0.15)"]
        Attack2["⚡ MOD-09 DAG 出現閉環循環依賴 (Cycle)"]
        Attack3["⚡ MOD-11 加加速度 Jerk 突變失控"]
        Attack4["⚡ 跨模組資料殘留與快取污染"]
    end

    subgraph Bus_Armor["[微總線硬性防護機制]"]
        Shield1["🛡️ 殘差硬門禁攔截，阻斷非法位姿進入下游"]
        Shield2["🛡️ 拓撲排序無環檢驗，檢測到環立即拋出異常"]
        Shield3["🛡️ Jerk 限制器硬切斷，回退 1.35x 安全阻尼"]
        Shield4["🛡️ 原地二階段 ZDR 覆寫，確保殘留 0.00MB"]
    end

    subgraph Deterministic_Safe_State["[確定性安全結果 (Safe State)]"]
        Safe1["✅ 拒絕錯誤導航，保持原位"]
        Safe2["✅ 阻斷死鎖，避免系統調度器僵死"]
        Safe3["✅ 避免底盤硬體衝擊與機械磨損"]
        Safe4["✅ 零跨域資料污染，密碼學取證完整"]
    end

    Attack1 --> Shield1 --> Safe1
    Attack2 --> Shield2 --> Safe2
    Attack3 --> Shield3 --> Safe3
    Attack4 --> Shield4 --> Safe4
```

---

### 表一：微匯流排防禦矩陣與硬性約束表 (Microbus Armor Matrix)

| 檢驗項目 | 車規標準規範 | 實測指標 / 閥值硬約束 | 實作防禦機制與熔斷處置 | 測試驗收規範 |
| :--- | :--- | :--- | :--- | :--- |
| **感測融合殘差門禁** | ISO 26262 ASIL-D | 位姿殘差 e <= 0.08 | 殘差超標立即阻斷轉發，啟動備份 IMU | `test_closure.py` (Test 1) |
| **DAG 循環依賴防禦** | 系統排程標準 | DAG 拓撲必須為嚴格無環有向圖 | 循環檢測演算法，發現環立即熔斷 | `test_closure.py` (Test 2) |
| **加加速度 Jerk 抑制** | 運動學平滑天規 | Jerk <= 1.0x 標稱閾值 | 阻尼狀態機介入，1.35x 幾何平滑過渡 | `test_closure.py` (Test 3) |
| **通訊延遲預算** | 硬實時通信規範 | 跨 5 階全鏈路時延 <= 5.0ms | 微秒級內核轉發，零動態記憶體分配 | `test_closure.py` (Test 4) |
| **記憶體殘留物理置零**| ZDR 雙重覆寫規範 | 銷毀後記憶體殘留必須 == 0.00 MB | 0xAA 緊隨 0x00 物理覆寫，主動 GC | `test_closure.py` (Test 5) |
| **密碼學審計完整性** | ISO/SAE 21434 WORM | 100% 條目具有 SHA-256 簽章 | 寫入不可篡改收執日誌 | `run_test_task.py` (Task 1) |
| **混沌極限高頻壓測** | 1,500 次混沌門禁 | 1,500 次全鏈路串接零中斷、零洩漏 | 環形緩衝區無鎖流轉，無記憶體堆積 | `run_test_task.py` (Task 2) |
