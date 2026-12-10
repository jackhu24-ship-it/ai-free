# PHANToM GRID :: SPEC_04_Dynamic_Physics_Critic (PG-MOD-04-CRITIC)
## 泰坦動態物理批判仲裁器與測地曲率阻尼自癒微內核白皮書

- **模組代號**：PG-MOD-04-CRITIC (MOD-04)
- **內部標記**：SPEC_04_Dynamic_Physics_Critic
- **專案基準**：`G:\我的雲端硬碟\260803_opencode\03_研發專區\PHANTOM_GRID_Aria_Titan\`
- **四圖一表藍圖抽屜**：`docs/blueprints/`
- **安全等級**：ISO 26262 ASIL-D 零容錯 / 容錯時間間隔 FTTI <= 50ms
- **幾何約束**：測地曲率漂移殘差標稱 e <= 0.08 / 突波 1.35x 阻尼介入 / e > 0.15 硬熔斷抱閘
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
│   ├── docs\blueprints\                                # 📐 獨立圖紙抽屜 (Rule 57)
│   │   ├── fig1_critic_topology.mmd                    # 【圖一】獨立拓撲圖原始碼
│   │   ├── fig2_critic_sequence.mmd                    # 【圖二】獨立時序圖原始碼
│   │   ├── fig3_critic_state_machine.mmd               # 【圖三】獨立狀態機原始碼
│   │   ├── fig4_critic_safety_gate.mmd                 # 【圖四】獨立安全防護原始碼
│   │   └── table1_critic_defense_matrix.csv            # 【表一】獨立 CSV 防禦矩陣
│   └── SPEC_04_Dynamic_Physics_Critic.md               # [本檔案] 白皮書母本 (SSOT)
│
└── 04_功能模組庫_Level2_Modules\dynamic_critic\
    ├── __init__.py                                     # 導出 Critic 仲裁微內核
    ├── critic_spec.py                                  # 軌道 B: 契約常數、曲率度量門禁與阻尼因子
    ├── critic_runner.py                                # 軌道 A: 四階段狀態機、幾何平滑與 ZDR 銷毀
    ├── test_critic_closure.py                          # Step 3: 三大閉環整合驗收測試
    └── run_critic_test_task.py                         # Step 4: 雙場景黑盒極限驗收與鋼印簽發

```

### 圖一：系統總體架構與拓撲圖 (graph TD)

```mermaid
   graph TD
    subgraph L0_Geometry_Ingress["[L0: 幾何與位姿特徵輸入]"]
        DiT_Pose["神經渲染特徵與位姿張量<br/>(Quaternion q / Position x)"]
        IMU_Feed["高頻 IMU / 輪速感知流<br/>(1kHz 角速度與加速度)"]
        SRAM_Window["SRAM 片上瞬態緩衝窗口<br/>(32KB 零拷貝 Staging)"]
    end

    subgraph L1_Critic_Metric["[L1: 物理度量與殘差解算核]"]
        Geodesic_Solver["測地線曲率求解核<br/>(Riemannian Metric g_ij)"]
        Kinematic_Guard["動力學極限檢測器<br/>(Torque <= 85Nm / a <= 12m/s²)"]
        Residual_Eval["殘差標量度量計 e<br/>(e = |K_actual - K_nominal|)"]
    end

    subgraph L2_Damping_Arbiter["[L2: 自適應阻尼仲裁微內核]"]
        Critic_FSM["Critic 多階阻尼狀態機"]
        Nominal_Pass["標稱放行 (Damping = 1.0x)"]
        Rigid_Damping["1.35x 剛性幾何阻尼注入器"]
        FTTI_Brake_Unit["FTTI <= 50ms ASIL-D 抱閘閥"]
    end

    subgraph L3_Governance["[L3: 物理銷毀與防偽存證金庫]"]
        ZDR_Purge["ZDR 雙重位元覆寫 (0xAA -> 0x00)"]
        WeakRef_Gate["弱引用斷言 (assert weakref is None)"]
        WORM_Vault["WORM-CRITIC SHA-256 存證鋼印"]
    end

    DiT_Pose --> SRAM_Window
    IMU_Feed --> SRAM_Window
    SRAM_Window --> Geodesic_Solver
    SRAM_Window --> Kinematic_Guard

    Geodesic_Solver --> Residual_Eval
    Kinematic_Guard --> Residual_Eval

    Residual_Eval -->|e <= 0.08| Nominal_Pass
    Residual_Eval -->|0.08 < e <= 0.15| Rigid_Damping
    Residual_Eval -->|e > 0.15 或動力學超限| FTTI_Brake_Unit

    Nominal_Pass --> Critic_FSM
    Rigid_Damping --> Critic_FSM
    FTTI_Brake_Unit --> Critic_FSM

    Critic_FSM --> ZDR_Purge
    ZDR_Purge --> WeakRef_Gate
    WeakRef_Gate --> WORM_Vault

```

### 圖二：全生命週期時序圖 (sequenceDiagram)

```mermaid
   sequenceDiagram
    autonumber
    actor Nexus as 中央調度大腦 (PG-NEXUS-CORE)
    participant Critic as 物理 Critic 仲裁器
    participant SRAM as 片上 SRAM 緩衝區
    participant Solver as 測地線幾何求解核
    participant FSM as 自適應阻尼狀態機
    participant ZDR as ZDR 物理銷毀引擎
    participant WORM as WORM 存證金庫

    Nexus->>Critic: 1. 派發本週期運動張量與位姿幀
    Critic->>SRAM: 2. 靜態預分配零拷貝裝載 (Zero-Alloc)
    Critic->>Solver: 3. 解算黎曼流形測地曲率誤差 e
    Solver-->>Critic: 4. 返回度量殘差純量 e
    
    activate Critic
    alt 幾何軌跡平滑 (e <= 0.08)
        Critic->>FSM: 5A. 維持 1.0x 標稱全速通過
        FSM-->>Nexus: 6A. 返回 NOMINAL 調度指令 (Damping=1.0x)
    else 幾何抖動漂移 (0.08 < e <= 0.15)
        Critic->>FSM: 5B. 觸發 1.35x 剛性幾何阻尼自癒
        FSM-->>Nexus: 6B. 返回 DAMPED 阻尼補償指令 (Damping=1.35x)
    else 嚴重發散或碰撞過載 (e > 0.15 或 Torque > 85Nm)
        Critic->>FSM: 5C. 觸發 ASIL-D 緊急抱閘熔斷
        FSM-->>Nexus: 6C. 下達 E-STOP 抱閘指令 (safe_state=True)
    end
    deactivate Critic

    Nexus->>ZDR: 7. 調度週期結束，請求銷毀幾何張量緩衝
    activate ZDR
    ZDR->>ZDR: 8. 雙重覆寫置零 (0xAA -> 0x00)，驗證 weakref is None
    ZDR-->>Nexus: 9. 簽發 0.00 MB 零殘留銷毀回執
    deactivate ZDR

    Nexus->>WORM: 10. 寫入批判仲裁決策鏈日誌
    activate WORM
    WORM->>WORM: 11. 簽署 SHA-256 不可篡改數位指紋
    WORM-->>Nexus: 12. 返回 PG-RECEIPT-CRITIC 權威收執碼
    deactivate WORM

```

### 圖圖三：ASIL-D 確定性調度狀態機與熔斷轉移圖 (stateDiagram-v2)

```mermaid
   stateDiagram-v2
    [*] --> CRITIC_STANDBY: 系統初始化 / SRAM 緩衝預分配

    CRITIC_STANDBY --> METRIC_EVALUATION: 裝載位姿與動力學特徵張量
    
    state METRIC_EVALUATION {
        [*] --> CheckKinematics: 扭矩 Torque <= 85Nm & 加速度 a <= 12m/s²
        CheckKinematics --> GeodesicCompute: 動力學正常
        CheckKinematics --> OverloadTrip: 碰撞或扭矩過載
        GeodesicCompute --> ResidualMeasure: 解算流形殘差 e
    }

    METRIC_EVALUATION --> CRITIC_NOMINAL: e <= 0.08 (標稱平滑)
    METRIC_EVALUATION --> DAMPED_DEGRADED: 0.08 < e <= 0.15 (抖動漂移)
    METRIC_EVALUATION --> EMERGENCY_TRIPPED: e > 0.15 或 OverloadTrip

    state DAMPED_DEGRADED {
        [*] --> InjectRigidDamping: 注入 1.35x 剛性阻尼係數
        InjectRigidDamping --> MonitorConvergence: 連續追蹤 3 幀幾何收斂性
    }

    DAMPED_DEGRADED --> CRITIC_NOMINAL: 抖動平滑收斂回 e <= 0.08
    DAMPED_DEGRADED --> EMERGENCY_TRIPPED: 連續 3 幀未收斂，升級抱閘

    state EMERGENCY_TRIPPED {
        [*] --> HardBrake: 啟動電子安全抱閘 (E-STOP=True)
        HardBrake --> IsolateHAL: 鎖死關節伺服，隔離驅動
    }

    CRITIC_NOMINAL --> ZDR_GOVERNANCE: 週期正常結算
    DAMPED_DEGRADED --> ZDR_GOVERNANCE: 阻尼自癒結算
    EMERGENCY_TRIPPED --> ZDR_GOVERNANCE: 故障處置結算

    state ZDR_GOVERNANCE {
        [*] --> BitwiseScrub: 雙程物理覆寫 (0xAA -> 0x00)
        BitwiseScrub --> AssertZeroResidual: assert weakref is None (0.00MB)
        AssertZeroResidual --> SealSHA256: 簽署 WORM-CRITIC 數位鋼印
    }

    ZDR_GOVERNANCE --> CRITIC_STANDBY: 推進至下一物理仲裁週期

```

### 圖圖四：全域安全邊界與多層級防禦隔離圖 (graph LR)

```mermaid
   graph LR
    subgraph Rigid_Hard_Ceilings["[剛性物理硬邊界 (Hard Ceilings)]"]
        HC1["關節極限扭矩紅線: Torque <= 85.0 Nm"]
        HC2["車規容錯時間間隔: FTTI <= 50.0 ms"]
        HC3["測地漂移殘差極限: e <= 0.15"]
        HC4["片上 SRAM 運算延遲: Latency <= 0.0015 ms"]
        HC5["記憶體物理殘留容忍: 嚴格 0.00 MB"]
    end

    subgraph Defense_Mechanisms["[自適應防禦處置機制 (Defenses)]"]
        DM1["SRAM 靜態零申請環形緩衝 (Zero-Alloc)"]
        DM2["1.35x 剛性幾何物理阻尼動態抑制"]
        DM3["連續 3 幀發散硬熔斷保護協議"]
        DM4["E-STOP 電子硬抱閘與關節阻抗鎖定"]
        DM5["0xAA -> 0x00 雙重覆寫物理清零 (ZDR Purge)"]
    end

    subgraph Audit_Mastering["[權威存證與審計金庫 (Vault)]"]
        AM1["WORM-CRITIC-SHA256 不可篡改數位指紋"]
        AM2["ASIL-D 軌跡仲裁決策審計日誌"]
        AM3["PG-RECEIPT-CRITIC 官方審計收執鋼印"]
    end

    HC1 --> DM4
    HC2 --> DM4
    HC3 --> DM2
    HC4 --> DM1
    HC5 --> DM5

    DM1 --> AM2
    DM2 --> AM2
    DM3 --> AM1
    DM4 --> AM1
    DM5 --> AM3

```

---

### 表一：泰坦物理 Critic 資源調配與臨界防禦矩陣表

| 階段別 (Phase) | 核心監測指標與合約變數 | 正常標稱規格 (Nominal) | 臨界超標門檻 (Critical Limit) | 自動防禦處置動作 (Action) | Fallback 逃生路徑 (Fallback Protocol) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress**<br/>特徵裝載與動力學審查 | **關節輸出極限扭矩**<br/>(`joint_torque_nm`) | <= 45.0 Nm (安全巡航) | **> 85.0 Nm**<br/>(機械過載或外力碰撞) | 立即切斷馬達使能，啟動電子抱閘。 | 切換至被動彈簧阻尼安全位 |
| **Phase 1: Ingress**<br/>末端瞬時加速度 | **末端加速度極限**<br/>(`end_effector_acc_mps2`) | <= 5.0 m/s² (平穩運動) | **> 12.0 m/s²**<br/>(軌跡失控突波) | 限制速度指令上限，觸發加速度硬鉗位。 | 回退至安全低速點動模式 |
| **Phase 2: Staging**<br/>片上運算延遲監控 | **SRAM 幾何求解時延**<br/>(`critic_compute_latency_ms`) | <= 0.0010 ms (1 微秒高速) | **> 0.0015 ms**<br/>(求解核運算阻塞) | 跳過高階曲率泰勒展開，採用一階線性逼近。 | 保持上一幀位姿幾何阻尼 |
| **Phase 3: Compute**<br/>測地曲率漂移殘差 | **曲率偏差度量計**<br/>(`geodesic_residual_e`) | e <= 0.08 (標稱平滑收斂) | **0.08 < e <= 0.15**<br/>(幾何軌跡抖動) | 動態注入 1.35x 剛性幾何阻尼平滑運動指令。 | 縮減步長並啟動 3 幀滑動均值 |
| **Phase 3: Compute**<br/>幾何發散硬熔斷 | **連續發散週期計數**<br/>(`consecutive_drift_count`) | 0 幀 (收斂良好) | **>= 3 幀**<br/>(連錯 3 週期未收斂) | 判定幾何解算失效，觸發 ASIL-D 硬熔斷抱閘。 | 切入唯讀安全孤島模式 |
| **Phase 4: Governance**<br/>記憶體物理銷毀 | **張量緩衝區殘留**<br/>(`critic_residual_mb`) | 0.00 MB (`weakref is None`) | **> 0.00 MB**<br/>(記憶體洩漏或指針殘留) | 執行 0xAA -> 0x00 雙重位元覆寫清零強制垃圾回收。 | 拋出 CRITICAL 異常並終止進程 |
| **Phase 4: Governance**<br/>不可篡改審計存證 | **決策序列表 SHA-256**<br/>(`critic_worm_audit_hash`) | 簽章通過且寫入 WORM 庫 | 外部篡改或指紋不符 | 鎖死控制器匯流排，簽發違規日誌並拒絕派發。 | 終止通訊並觸發告警自毀 |