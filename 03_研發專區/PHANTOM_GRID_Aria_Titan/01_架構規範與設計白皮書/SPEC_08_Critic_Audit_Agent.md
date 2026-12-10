# PHANToM Grid 技術白皮書：critic-audit-agent
**模組代號** : PG-MOD-08-CRITIC
**架構階層** : 04_功能模組庫_Level2_Modules/critic_agent/
**上游依賴** : nexus_master_brain (SPEC_13), spatial_temporal_anchor (SPEC_04), distributed_swarm (SPEC_07), rust_sram_bridge (SPEC_18)
**下游介面** : DiT 主管線去噪步進迴圈 / 幾何姿態校正總線 / Flight Recorder 審計黑盒子 (SPEC_19)
**規範版本** : v2.5.0-phantom-titan
**安全等級** : ISO 26262 ASIL-D 零腦裂架構
**法定落款** : [ RATIFIED & CO-SIGNED BY: 🎖️ COMMANDER JACK HU ✕ 👩‍💼 EXECUTIVE SECRETARY XIAOMI ]

---

### 📂 模組實體檔案結構樹狀圖 (方案 A: 架構抽屜宣告)

```text
PHANToM_GRID_Aria_Titan\
├── 01_頂層總綱與架構_Specs\
│   └── SPEC_08_Critic_Audit_Agent.md                # [本檔案] 自省審計與動態門閥白皮書
├── 02_基底元素庫_Level0_Elements\
│   └── geometric_loss_primitives.py                 # Level 0: 對極幾何與四元數底層損失算子
├── 03_原子小配件_Level1_Parts\
│   ├── critic_score_evaluator.py                    # Level 1: 即時特徵打分與阻尼裁決配件
│   └── threshold_gatekeeper.py                      # Level 1: ASIL-D 幾何門閥與熔斷攔截器
├── 04_功能模組庫_Level2_Modules\
│   └── critic_agent\
│       ├── critic_spec.py                           # Level 2 軌道一: Pydantic 門閥合約與評分 Schema
│       ├── critic_runner.py                         # Level 2 軌道二: Triton 批次幾何打分與四階段 Runner
│       ├── test_closure.py                          # 閉環 1: 幾何畸變熔斷與阻尼收縮單元測試
│       ├── pipeline_integration.py                  # 閉環 2: 注入去噪循環之非阻塞打分適配器
│       └── zdr_audit.py                             # 閉環 3: Scratchpad 就地清零與 S3 審計存證
└── 05_任務驗收庫_Level3_Tasks\
    └── task_pg_mod_08_critic\
        ├── task_spec.yaml                           # Level 3 驗收: 50GB 顯存宣告與混沌畸變注入設定
        └── run_test_task.py                         # Level 3 驗收: Scenario A (基準) & B (漂移熔斷) 測試

```

### 圖一：系統總體架構與拓撲圖 (graph TD)

```mermaid
   graph TD
    subgraph Phase1_Ingress ["Phase 1: Ingress Gateway & Contract Guard (特徵進港與合約閘門)"]
        DiT_In["DiT 去噪中介潛在特徵 (B, C, H, W)"] --> PydanticGate["Pydantic Ingress Validator (合約校驗)"]
        Pose_In["4D 姿態外參矩陣 & 四元數 (B, 7)"] --> PydanticGate
        PydanticGate --> QuatCheck{"四元數流形校準 ||q|| = 1.0?"}
        QuatCheck -- Pass --> VRAMCheck{"VRAMGuard 水位 < 45GB?"}
        QuatCheck -- Fail --> QuatNorm["Gram-Schmidt 投影歸一化"]
        QuatNorm --> VRAMCheck
        VRAMCheck -- Over 50GB --> HardReject["VRAM OOM 熔斷攔截 & 丟棄幀"]
    end

    subgraph Phase2_Staging ["Phase 2: Staging & Lock-Free Ring Pool (特徵暫存與非阻塞雙流)"]
        VRAMCheck -- Nominal --> StagingPool["靜態 Zero-Alloc 顯存環形池"]
        StagingPool --> Stream_Critic["CUDA Stream A: Critic 打分流 (非阻塞)"]
        StagingPool --> Stream_Main["CUDA Stream B: 主管線前傳流"]
        Stream_Main -.->|"cudaEventRecord (feat_ready)"| EventBarrier["CUDA 同步事件屏障"]
        Stream_Critic -.->|"cudaStreamWaitEvent"| EventBarrier
    end

    subgraph Phase3_Compute ["Phase 3: Compute & Epipolar Critic Kernel (幾何打分與阻尼裁決)"]
        EventBarrier --> TritonCritic["Triton Fused Epipolar Error Kernel"]
        TritonCritic --> ScoreCalc["自省綜合評分計算 (Score S)"]
        ScoreCalc --> GateArbiter{"Score S >= 0.82 且 e <= 0.08?"}
        GateArbiter -- Yes --> FastCommit["綠色放行: 步長係數 1.0x (Nominal)"]
        GateArbiter -- 0.08 < e <= 0.15 --> DampingTrip["黃色警告: 注入 1.35x 剛性收縮阻尼"]
        GateArbiter -- e > 0.15 或 連續 3 幀違規 --> CircuitTrip["紅色熔斷: Freeze 凍結上一安全幀"]
    end

    subgraph Phase4_Governance ["Phase 4: Governance & ZDR Purge (審計封印與記憶體銷毀)"]
        FastCommit --> GovernanceFSM["ASIL-D 裁決收執簽發"]
        DampingTrip --> GovernanceFSM
        CircuitTrip --> GovernanceFSM
        GovernanceFSM --> ZDRPurge["ZDR: Scratchpad 物理置零 zero_()"]
        ZDRPurge --> BlackboxSeal["Flight Recorder WORM SHA-256 存證"]
    end

```

### 圖二：全生命週期時序互動流向圖 (sequenceDiagram)

```mermaid
   sequenceDiagram
    autonumber
    participant DIT as DiT Pipeline / Denoise Loop
    participant GW as Critic Ingress Gateway
    participant SCH as Dual-Stream Scheduler
    participant KRN as Triton Epipolar Critic Kernel
    participant FSM as Damping & Gating Arbiter
    participant REC as Flight Recorder (SPEC_19)
    participant ZDR as ZDR Governance Officer

    DIT->>GW: 提交當前 Step 特徵 (Latents, Quaternions, Step_ID)
    GW->>GW: 檢查顯存水位 (< 50GB) 與四元數正規性
    GW->>SCH: 派發特徵至評估靜態暫存池
    
    rect rgb(20, 32, 48)
    note right of SCH: 非阻塞雙流並行評估 (Latency < 2.0ms)
    SCH->>KRN: 啟動 Triton 幾何對極殘差矩陣計算 (Stream A)
    SCH->>DIT: 允許主管線預取下一層權重 (Stream B)
    KRN-->>SCH: 產出殘差指標 e 與自省評分 S
    end

    SCH->>FSM: 送交指標 (e_drift, Critic_Score, Step_ID)
    
    alt 正常收斂 (e <= 0.08 且 S >= 0.82)
        FSM-->>DIT: 簽發 PASS 回執，維持 1.0x 正常去噪步長
    else 微漂移 (0.08 < e <= 0.15)
        FSM->>FSM: 動態啟動 1.35x 阻尼衰減 (Damping Factor)
        FSM-->>DIT: 傳回 DAMPED_UPDATE，平滑收縮特徵更新量
    else 幾何發散或 NaN/Inf (e > 0.15 或連續 3 幀超標)
        FSM->>FSM: 觸發 Anchor Freeze 熔斷抱閘
        FSM-->>DIT: 強制拒絕當前更新，回退至上一安全幀
    end

    FSM->>REC: 壓入 ASIL-D 審計收執與決策指紋日誌
    FSM->>ZDR: 請求銷毀評估中介張量
    ZDR->>ZDR: 執行 scratchpad.zero_() 實體置零與弱引用檢查
    ZDR-->>DIT: 雙流同步握手解鎖，進入下一去噪週期

```

### 圖三：動態數值與阻尼狀態轉移圖 (stateDiagram-v2)

```mermaid
   stateDiagram-v2
    [*] --> STATE_STANDBY: 模組冷啟動與顯存池預分配

    STATE_STANDBY --> STATE_INGRESS_EVAL: 收到去噪 Step 特徵幀
    
    state STATE_INGRESS_EVAL {
        [*] --> CheckVRAM
        CheckVRAM --> CheckNorm: VRAM <= 45GB
        CheckVRAM --> HardMeltdown: VRAM > 50GB (OOM Trip)
        CheckNorm --> IngressPassed: ||q|| = 1.0 正交合格
    }

    STATE_INGRESS_EVAL --> STATE_NOMINAL_SCORING: 驗收通過，進入雙流計算
    STATE_INGRESS_EVAL --> STATE_HARD_REJECT: 顯存爆表或四元數奇異崩潰

    state STATE_NOMINAL_SCORING {
        [*] --> EpipolarCompute
        EpipolarCompute --> ScoreEvaluation: 計算殘差 e 與評分 S
        ScoreEvaluation --> [*]
    }

    STATE_NOMINAL_SCORING --> STATE_FAST_COMMIT: e <= 0.08 且 S >= 0.82 (綠色基準)
    STATE_NOMINAL_SCORING --> STATE_DAMPING_ENGAGED: 0.08 < e <= 0.15 (黃色漂移)
    STATE_NOMINAL_SCORING --> STATE_CIRCUIT_TRIPPED: e > 0.15 或 連續超標 >= 3 幀 (紅色熔斷)

    state STATE_DAMPING_ENGAGED {
        [*] --> CalcDampingFactor
        CalcDampingFactor --> ApplyShrink: 注入 1.35x 剛性係數
        ApplyShrink --> DampedPass: 更新步長平滑縮小
        DampedPass --> [*]
    }

    state STATE_CIRCUIT_TRIPPED {
        [*] --> LockAnchor
        LockAnchor --> RollbackPrevious: 拒絕新特徵，復用前一安全幀
        RollbackPrevious --> AlertWORM: 觸發 ASIL-D 安全抱閘告警
        AlertWORM --> [*]
    }

    STATE_FAST_COMMIT --> STATE_ZDR_PURGE: 提交特徵更新
    STATE_DAMPING_ENGAGED --> STATE_ZDR_PURGE: 提交阻尼修正特徵
    STATE_CIRCUIT_TRIPPED --> STATE_ZDR_PURGE: 提交回退特徵

    state STATE_ZDR_PURGE {
        [*] --> InPlaceZero: scratchpad.zero_()
        InPlaceZero --> ReleaseRef: 斷開強引用，gc.collect()
        ReleaseRef --> WeakRefVerify: assert weakref is None (0.00MB 殘留)
        WeakRefVerify --> [*]
    }

    STATE_ZDR_PURGE --> STATE_STANDBY: 簽發 WORM SHA-256 存證，回歸待命
    STATE_HARD_REJECT --> STATE_STANDBY: 清理暫存，記錄錯誤  

```

### 圖四：安全邊界、顯存熔斷與幾何防護隔離圖 (graph LR)

```mermaid
   graph LR
    subgraph VRAM_Safety_Wall ["顯存邊界隔離區 (VRAMGuard Wall)"]
        V1["綠色安全水位: <= 45.0 GiB<br/>(常態全通量非阻塞執行)"]
        V2["黃色警告水位: 45.0 ~ 48.0 GiB<br/>(強制回收非關鍵暫存)"]
        V3["紅色硬熔斷線: > 50.0 GiB<br/>(立即拒絕 Ingress 並強制 ZDR 清零)"]
    end

    subgraph Geometric_Safety_Fence ["幾何與數值約束防線 (ASIL-D Contract)"]
        G1["四元數模長容差: ||q|| = 1.0 ± 1e-4"]
        G2["對極幾何標稱殘差: e <= 0.08"]
        G3["自省評分下限: Score S >= 0.82"]
        G4["數值極端門禁: NaN/Inf 容許度 = 0"]
    end

    subgraph Defense_Execution_Bay ["防禦處置與隔離操作 (Defense Bay)"]
        A1["1.35x 剛性動態阻尼漸入 (步長平滑衰減)"]
        A2["Anchor Freeze 抱閘 (凍結前一安全幀)"]
        A3["ZDR 雙重物理置零 (0x00 覆寫 + weakref 審計)"]
        A4["Flight Recorder WORM 不可篡改黑盒子日誌"]
    end

    VRAM_Safety_Wall --> Defense_Execution_Bay
    Geometric_Safety_Fence --> Defense_Execution_Bay

```

---

### 表一：系統資源調配、臨界邊界與防禦矩陣表

| 階段別 (Phase) | 核心監控指標與合約變數 | 正常工作規格 (Nominal Spec) | 臨界超標門檻 (Critical Limit) | 自動防禦處置動作 (Action) | Fallback 逃生路徑 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress**<br/>顯存安全與合約校驗 | **顯存佔用水位**<br/>(`vram_peak_gb`) | <= 45.0 GiB | **> 50.0 GiB (硬熔斷)** | 立即拒絕當前特徵幀輸入，觸發顯存集體保護。 | 丟棄批次並復用前一安全幀 |
| **Phase 1: Ingress**<br/>四元數正交性檢查 | **四元數姿態模長偏差**<br/>(`quat_norm_error`) | \|\|q\|\| = 1.0 ± 1e-4 | **> 1e-3 (流形畸變)** | 強制執行 Gram-Schmidt 正則化正交投影。 | 回退至單位四元數 [0,0,0,1] |
| **Phase 2: Staging**<br/>評估佇列與延遲控制 | **評估分發延遲**<br/>(`eval_dispatch_ms`) | <= 0.80 ms | **> 2.00 ms (管線阻塞)** | 旁路切換至低維度特徵抽樣打分模式。 | 啟用稀疏採樣評價矩陣 |
| **Phase 2: Staging**<br/>顯存靜態池分配 | **中介顯存動態分配數**<br/>(`runtime_alloc_count`) | 0 次 (Zero-Alloc 預分配) | **> 0 次 (檢測到 cudaMalloc)** | 阻斷動態記憶體分配，強制重定向至靜態環形池。 | 強制執行顯存快取清空 |
| **Phase 3: Compute**<br/>對極幾何殘差審查 | **光度/幾何漂移誤差**<br/>(`e_drift`) | e <= 0.08 | **0.08 < e <= 0.15 (輕度漂移)** | 啟動 **1.35x 剛性動態阻尼**，平滑收縮梯度步長。 | 縮小特徵更新增益 |
| **Phase 3: Compute**<br/>自省審計評分門禁 | **Critic 綜合置信分**<br/>(`critic_score_s`) | S >= 0.82 | **< 0.70 或 NaN/Inf** | 判定特徵存在幻覺發散，進入 **Anchor Freeze** 抱閘。 | 拒絕更新並回退至歷史錨點 |
| **Phase 3: Compute**<br/>連續發散次數監控 | **連續超標違規幀數**<br/>(`consecutive_breach`) | 0 幀 | **>= 3 幀 (結構性崩潰)** | 強制切斷去噪循環，標記異常並向調度大腦發出熔斷中斷。 | 觸發管線全域安全復位 |
| **Phase 4: Governance**<br/>物理銷毀與記憶體清理 | **Scratchpad 記憶體殘留**<br/>(`zdr_residual_mb`) | 0.00 MB (assert is None) | **> 0.00 MB (弱引用未釋放)** | 執行張量暴力實體置零 (`zero_()`) 與 `gc.collect()`。 | 拋出 CRITICAL 終止異常防止洩漏 |
| **Phase 4: Governance**<br/>審計存證日誌入庫 | **審計指紋簽章有效性**<br/>(`audit_seal_verified`) | SHA-256 簽核日誌通過 | 雜湊計算分叉 / 檔案鎖死 | 異步重試並將 Audit Hash 壓入 Flight Recorder 黑盒子。 | 降級輸出本地 Memory Seal Log |