# PHANToM GRID :: SPEC_10_Cognitive_Reasoning_Engine (PG-MOD-10-COG)
## 泰坦認知推理與多模態決策引擎微內核白皮書

- **模組代號**：PG-MOD-10-COG (MOD-10)
- **內部標記**：SPEC_10_Cognitive_Reasoning_Engine
- **專案基準**：`G:\我的雲端硬碟\260803_opencode\03_研發專區\PHANTOM_GRID_Aria_Titan\`
- **四圖一表藍圖抽屜**：`docs/blueprints/SPEC_10_Cognitive_Reasoning/`
- **安全等級**：ISO 26262 ASIL-D 零容錯 / 容錯時間間隔 FTTI <= 50ms
- **推理機制**：貝葉斯決策樹 / 不確定性量化熵值過濾 (Confidence Score >= 0.65)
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
│   ├── docs\blueprints\SPEC_10_Cognitive_Reasoning\    # 📐 專屬獨立圖紙抽屜 (防覆蓋)
│   │   ├── fig1_cognitive_topology.mmd                 # 【圖一】獨立拓撲圖原始碼
│   │   ├── fig2_cognitive_sequence.mmd                 # 【圖二】獨立時序圖原始碼
│   │   ├── fig3_cognitive_state_machine.mmd            # 【圖三】獨立狀態機原始碼
│   │   ├── fig4_cognitive_safety_gate.mmd              # 【圖四】獨立安全防護原始碼
│   │   └── table1_cognitive_defense_matrix.csv         # 【表一】獨立 CSV 防禦矩陣
│   └── SPEC_10_Cognitive_Reasoning_Engine.md           # [本檔案] 白皮書母本 (SSOT)
│
└── 04_功能模組庫_Level2_Modules\cognitive_reasoning\
    ├── __init__.py                                     # 導出認知推理引擎介面
    ├── cognitive_spec.py                               # 軌道 B: 契約常數、信心門檻與決策結構
    ├── cognitive_runner.py                             # 軌道 A: 四階段狀態機、1.35x 阻尼與 ZDR
    ├── test_cognitive_closure.py                       # Step 3: 三大閉環整合驗收測試
    └── run_cognitive_test_task.py                      # Step 4: 雙場景黑盒極限驗收與鋼印簽發

```

### 圖一：系統總體架構與拓撲圖 (graph TD)

```mermaid
   graph TD
    subgraph L0_Cognitive_Ingress["[L0: 多模態認知輸入流]"]
        Nexus_Task["MOD-09 中央編排任務流"]
        Sensor_Context["MOD-06 具身感知上下文"]
        Critic_Feedback["MOD-04 物理批判仲裁反饋"]
    end

    subgraph L1_Cognitive_Core["[L1: 泰坦認知推理與不確定性核]"]
        Uncertainty_Gate["不確定性量化哨兵<br/>(Confidence Score >= 0.85)"]
        Bayesian_Arbiter["貝葉斯決策樹與 1.35x 阻尼調節器"]
    end

    subgraph L2_Action_Planning["[L2: 安全動作規劃與執行池]"]
        MCP_Executor["MOD-05 具身 MCP 工具執行"]
        Safety_Valence["ASIL-D 倫理與安全價值閘道"]
        Actuator_Command["車載具身運動控制指令"]
    end

    subgraph L3_Governance["[L3: 物理銷毀與防偽存證金庫]"]
        ZDR_Purge["ZDR 雙重位元覆寫 (0xAA -> 0x00)"]
        WeakRef_Gate["弱引用斷言 (assert weakref is None)"]
        WORM_Vault["WORM-COGNITIVE SHA-256 存證鋼印"]
    end

    Nexus_Task --> Uncertainty_Gate
    Sensor_Context --> Uncertainty_Gate
    Critic_Feedback --> Uncertainty_Gate

    Uncertainty_Gate --> Bayesian_Arbiter
    Bayesian_Arbiter --> MCP_Executor
    Bayesian_Arbiter --> Safety_Valence

    Safety_Valence --> Actuator_Command
    Actuator_Command --> ZDR_Purge
    ZDR_Purge --> WeakRef_Gate
    WeakRef_Gate --> WORM_Vault

```

### 圖二：全生命週期時序圖 (sequenceDiagram)

```mermaid
   sequenceDiagram
    autonumber
    actor Source as 上游編排源 (Nexus/MCP)
    participant Engine as 認知推理引擎 (cognitive_runner)
    participant Arbiter as 貝葉斯決策仲裁器
    participant Safety as ASIL-D 安全過濾閘道
    participant ZDR as ZDR 物理銷毀引擎
    participant WORM as WORM 存證金庫

    Source->>Engine: 1. 提交多模態決策推理請求 (Reasoning Context)
    Engine->>Arbiter: 2. 計算信心指數與不確定性變異 (Entropy)

    activate Arbiter
    alt 信心顯著且推理極速 (Confidence >= 0.85, Latency <= 1.5ms)
        Arbiter-->>Engine: 3A. 標稱決策，授權 1.0x 動作執行
        Engine->>Safety: 4A. 物理安全與幾何合規核驗
        Safety-->>Source: 5A. 執行具身安全動作
    else 信心邊際或輕度混淆 (0.65 <= Confidence < 0.85)
        Arbiter-->>Engine: 3B. 注入 1.35x 決策謹慎阻尼
        Engine-->>Source: 4B. 返回 DAMPED 降級保守策略
    else 認知崩潰或信心過低 (Confidence < 0.65 或逾時)
        Arbiter-->>Engine: 3C. 觸發 ASIL-D 硬熔斷抱閘 (E-STOP=True)
        Engine-->>Source: 4C. 下達 EMERGENCY_TRIPPED 凍結
    end
    deactivate Arbiter

    Source->>ZDR: 6. 推理週期完結，請求銷毀特徵記憶體
    activate ZDR
    ZDR->>ZDR: 7. 雙重位元覆寫 (0xAA -> 0x00)，驗證 weakref is None
    ZDR-->>Source: 8. 簽發 0.00 MB 零殘留銷毀回執
    deactivate ZDR

    Source->>WORM: 9. 提交認知決策審計鏈
    activate WORM
    WORM->>WORM: 10. 簽署 SHA-256 數位鋼印
    WORM-->>Source: 11. 返回 PG-RECEIPT-COGNITIVE 權威收執碼
    deactivate WORM

```

### 圖三：ASIL-D 確定性調度狀態機與熔斷轉移圖 (stateDiagram-v2)

```mermaid
   stateDiagram-v2
    [*] --> COGNITIVE_STANDBY: 系統初始化 / 決策樹預加載 / 貝葉斯權重對齊

    COGNITIVE_STANDBY --> REASONING_INGRESS: 接收多模態認知上下文
    
    state REASONING_INGRESS {
        [*] --> ComputeEntropy
        ComputeEntropy --> ValidateConfidence: 評估模型信心指數 (Score)
        ValidateConfidence --> DecisionNominal: Score >= 0.85 (高信心直通)
        ValidateConfidence --> DecisionDamped: 0.65 <= Score < 0.85 (謹慎阻尼)
        ValidateConfidence --> CognitiveMeltdown: Score < 0.65 (認知崩潰熔斷)
    }

    REASONING_INGRESS --> DECISION_COMMITTED: 決策安全合規，派發動作
    REASONING_INGRESS --> DAMPED_DEGRADED: 觸發 1.35x 保守決策阻尼
    REASONING_INGRESS --> EMERGENCY_TRIPPED: 觸發 ASIL-D 緊急安全煞停

    state DAMPED_DEGRADED {
        [*] --> ApplyConservativeBias: 注入保守運動學偏置
        ApplyConservativeBias --> MonitorEntropyStability: 連續追蹤 3 輪信心
    }

    DAMPED_DEGRADED --> DECISION_COMMITTED: 信心回升，重返標稱決策態
    DAMPED_DEGRADED --> EMERGENCY_TRIPPED: 信心持續潰散，升級抱閘

    state EMERGENCY_TRIPPED {
        [*] --> TriggerESTOP: 啟動全車安全抱閘 (E-STOP=True)
        TriggerESTOP --> FallbackSafePark: 切入備用安全停車態
    }

    DECISION_COMMITTED --> ZDR_GOVERNANCE: 動作派發結算完畢
    DAMPED_DEGRADED --> ZDR_GOVERNANCE: 降級輪次結算完畢
    EMERGENCY_TRIPPED --> ZDR_GOVERNANCE: 故障處置結算完畢

    state ZDR_GOVERNANCE {
        [*] --> BitwiseScrub: 雙程物理覆寫 (0xAA -> 0x00)
        BitwiseScrub --> AssertZeroResidual: assert weakref is None (0.00MB)
        AssertZeroResidual --> SealSHA256: 簽署 WORM-COGNITIVE 數位鋼印
    }

    ZDR_GOVERNANCE --> COGNITIVE_STANDBY: 推進至下一認知推理週期

```

### 圖四：全域安全邊界與多層級防禦隔離圖 (graph LR)

```mermaid
   graph LR
    subgraph Rigid_Hard_Ceilings["[剛性物理硬邊界 (Hard Ceilings)]"]
        HC1["認知推理最大延遲: Latency <= 2.5 ms"]
        HC2["車規容錯時間間隔: FTTI <= 50.0 ms"]
        HC3["模型最低信心紅線: Score >= 0.65"]
        HC4["決策路徑分支覆蓋率: 嚴格 100%"]
        HC5["記憶體物理殘留容忍: 嚴格 0.00 MB"]
    end

    subgraph Defense_Mechanisms["[自適應防禦處置機制 (Defenses)]"]
        DM1["貝葉斯不確定性量化與熵值過濾哨兵"]
        DM2["1.35x 保守決策偏置與運動學阻尼平滑"]
        DM3["ASIL-D 倫理安全閘道與幾何合規核驗"]
        DM4["E-STOP 全車安全抱閘與備用停車機制"]
        DM5["0xAA -> 0x00 雙重覆寫物理置零 (ZDR Purge)"]
    end

    subgraph Audit_Mastering["[權威存證與審計金庫 (Vault)]"]
        AM1["WORM-COGNITIVE-SHA256 不可篡改數位指紋"]
        AM2["認知推理全鏈路決策審計日誌"]
        AM3["PG-RECEIPT-COGNITIVE 官方審計收執鋼印"]
    end

    HC1 --> DM1
    HC2 --> DM4
    HC3 --> DM2
    HC4 --> DM3
    HC5 --> DM5

    DM1 --> AM2
    DM2 --> AM2
    DM3 --> AM1
    DM4 --> AM1
    DM5 --> AM3

```

---

### 表一：泰坦認知推理引擎資源調配與臨界防禦矩陣表

| 階段別 (Phase) | 核心監測指標與合約變數 | 正常標稱規格 (Nominal) | 臨界超標門檻 (Critical Limit) | 自動防禦處置動作 (Action) | Fallback 逃生路徑 (Fallback Protocol) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress**<br/>模型信心指數閾值 | **模型信心得分**<br/>(`model_confidence_score`) | Score >= 0.85 (高信心) | **Score < 0.65**<br/>(認知崩潰或混淆) | 觸發硬熔斷抱閘 E-STOP=True，拒絕派發。 | 切入備用安全停車態 |
| **Phase 1: Ingress**<br/>推理延遲合規性 | **認知推理執行延遲**<br/>(`reasoning_latency_ms`) | <= 1.5 ms (實時推理) | **> 2.5 ms**<br/>(決策超時) | 注入 1.35x 決策謹慎阻尼，延遲收斂。 | 採用前一幀保守決策軌跡 |
| **Phase 2: Staging**<br/>熵值變異監測 | **決策熵值變異數**<br/>(`entropy_variance_v`) | v <= 0.15 (狀態穩定) | **0.35 < v**<br/>(混淆度偏高) | 啟動決策樹加權重採樣，降低激進策略。 | 降級為保守搜索模式 |
| **Phase 3: Compute**<br/>安全價值閘道 | **ASIL-D 倫理合規性**<br/>(`safety_valence_check`) | 100% 通過 ASIL-D 閘道 | 倫理或安全邊界衝突 | 攔截該動作指令，強制修正為安全向量。 | 執行原地緩衝煞停 |
| **Phase 3: Compute**<br/>車規級硬熔斷抱閘 | **認知推理容錯間隔**<br/>(`cognitive_ftti_latency_ms`) | <= 15.0 ms (即時反應) | **> 50.0 ms**<br/>(超出 ASIL-D 容錯上限) | 觸發硬熔斷抱閘 (E-STOP=True)，全域凍結。 | 鎖死伺服切入安全停車態 |
| **Phase 4: Governance**<br/>物理銷毀與零殘留 | **認知緩衝區記憶體殘留**<br/>(`cognitive_buffer_residual_mb`) | 0.00 MB (`weakref is None`) | **> 0.00 MB**<br/>(記憶體洩漏或指針殘留) | 執行 0xAA -> 0x00 雙重覆寫清零強制 GC。 | 拋出 CRITICAL 終止進程 |
| **Phase 4: Governance**<br/>不可篡改審計存證 | **認知決策鏈 SHA-256**<br/>(`cognitive_worm_audit_hash`) | 簽章通過且寫入 WORM 庫 | 外部篡改或指紋不符 | 鎖死控制器匯流排，簽發違規日誌並拒絕派發。 | 終止通訊並觸發告警自毀 |