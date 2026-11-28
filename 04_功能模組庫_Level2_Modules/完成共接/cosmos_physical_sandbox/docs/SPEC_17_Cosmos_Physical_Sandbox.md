# SPEC_17 :: Cosmos Physical Self-Play Sandbox Specification
Full Spec-First Architecture Whitepaper (§3.4.38 & §3.4.40 Sovereign Constitution)

---

## 1. System Overall Topology Diagram (圖一：系統總體架構與拓撲圖)

```mermaid
graph TD
    subgraph Phase1 [Phase 1: Ingress and Safety Guard]
        CROSS_INGRESS(Cross-Embodiment Telemetry Ingress) --> NONCE_GUARD(Nonce and 50GB VRAM Guard)
        NONCE_GUARD --> SRAM_STAGING(Pinned Host-to-Device SRAM Staging)
    end
    subgraph Level1 [Level 1: 1.85us Physics Triton Kernel]
        SRAM_STAGING --> TRITON_PHYSICS(Triton Conservation and Manifold Kernel)
        TRITON_PHYSICS --> SRAM_GUARD(Zero Bank Conflict SRAM Guard)
    end
    subgraph Level2 [Level 2: OSCAR and Cosmos 3 Nexus]
        SRAM_GUARD --> EMBODIMENT_MAP(OSCAR Cross-Embodiment Action Mapper)
        EMBODIMENT_MAP --> SELFPLAY_ROLLOUT(Cosmos 3 Physical Self-Play Rollout)
        SELFPLAY_ROLLOUT --> CONSERVATION_CHK(Energy and Momentum Invariant Arbiter)
    end
    subgraph Phase3 [Phase 3: 1.35x Kinematic Damping Governor]
        CONSERVATION_CHK --> DRIFT_CHK{Physics Drift Over 0.15?}
        DRIFT_CHK -- Nominal --> DAMP_NOM(Nominal Damping 1.00x)
        DRIFT_CHK -- Violation --> DAMP_ACT(Active Damping Jump 1.35x)
        DAMP_NOM --> ACTUATION(Physics Verified Trajectory Stream)
        DAMP_ACT --> ACTUATION
    end
    subgraph Phase4 [Phase 4: ASIL-D Meltdown and ZDR Vault]
        ACTUATION --> VRAM_CHK{VRAM Over 50GB?}
        VRAM_CHK -- Yes --> HARD_ESTOP(ASIL-D Meltdown Hardware E-STOP)
        VRAM_CHK -- No --> PURGE(2-Pass ZDR Bitwise Purge 0xAA to 0x00)
        PURGE --> WORM_VAULT(WORM Audit Receipt Engine PG-RECEIPT-COSMOS)
    end
```

---

## 2. Full Lifecycle Sequence Diagram (圖二：全生命週期時序圖)

```mermaid
sequenceDiagram
    autonumber
    actor Arbiter as Cosmos Physical Simulator / Hardware
    participant Sentinel as Ingress Sentinel (Phase 1)
    participant SRAM as Triton Physics Microkernel
    participant Engine as OSCAR Cross-Embodiment Engine
    participant Governor as 1.35x Damping Governor (Phase 3)
    participant Vault as 2-Pass ZDR & WORM Vault (Phase 4)

    Arbiter->>Sentinel: Dispatch Cross-Embodiment Telemetry Frame
    Sentinel->>Sentinel: Assert Ingress Nonce & VRAM (<50GB)
    Sentinel->>SRAM: Zero-Copy Load into Pinned L1 SRAM
    SRAM->>SRAM: Run Manifold Projection (Latency <= 1.85us)
    SRAM->>Engine: Forward Aligned State Tensors
    Engine->>Engine: Run Cosmos 3 Physical Self-Play Rollout
    Engine->>Governor: Emit Physics Drift Rate & Energy Residual
    alt Physics Drift > 0.15 or Momentum Jitter Detected
        Governor->>Governor: Force Dynamic 1.35x Rigid Damping Jump
    else Strict Conservation Nominal Trajectory
        Governor->>Governor: Maintain Nominal 1.00x Damping
    end
    Governor->>Arbiter: Stream Validated Trajectory Vector
    Arbiter->>Vault: Physical Step Closure Complete
    Vault->>Vault: 2-Pass Bitwise Overwrite (0xAA -> 0x00)
    Vault-->>Arbiter: Sign Monotonic Receipt (WORM-COSMOS-PASS)
```

---

## 3. Dynamic Values & Damping State Diagram (圖三：動態數值與阻尼狀態圖)

```mermaid
stateDiagram-v2
    [*] --> STATE_IDLE: System Boots & OSCAR Topologies Check
    STATE_IDLE --> STATE_INGRESS: Cross-Embodiment Telemetry Verified (VRAM < 50GB)
    STATE_INGRESS --> STATE_PHYSICS_KERNEL: SRAM Latency <= 1.85us Verified
    STATE_PHYSICS_KERNEL --> STATE_DAMPED_THROTTLE: Physical Drift Spike (>0.15) (Damping = 1.35x)
    STATE_DAMPED_THROTTLE --> STATE_PHYSICS_KERNEL: Conservation Law Re-established (<=0.05)
    STATE_PHYSICS_KERNEL --> STATE_HARD_ESTOP: VRAM >= 50.0GB or Energy Explosion
    STATE_PHYSICS_KERNEL --> STATE_ZDR_PURGE: Self-Play Succeeded (Zero Drift)
    STATE_HARD_ESTOP --> STATE_ZDR_PURGE: ASIL-D Emergency Lock & Zeroize
    STATE_ZDR_PURGE --> [*]: Bitwise Clean (0x00) & WORM Sealed
```

---

## 4. Security Boundary & Meltdown Diagram (圖四：安全邊界與顯存熔斷圖)

```mermaid
graph LR
    subgraph Zone0 [Zone 0: Nominal Zone]
        N1(VRAM: 0.0 - 45.0 GB)
        N2(SRAM Latency: <= 1.85 us)
        N3(Physical Drift: <= 0.08)
        N4(Kinematic Damping: 1.00x)
    end
    subgraph Zone1 [Zone 1: Warning Throttle Zone]
        T1(VRAM: 45.0 - 50.0 GB)
        T2(Physical Drift: 0.08 - 0.15)
        T3(Damping Jump: 1.35x Active)
    end
    subgraph Zone2 [Zone 2: ASIL-D Meltdown]
        M1(VRAM: >= 50.0 GB Hard E-STOP)
        M2(Physical Drift: > 0.15 Violation)
        M3(FTTI Lock: <= 50.0 ms)
        M4(2-Pass ZDR Purge)
    end
    Zone0 --> Zone1
    Zone1 --> Zone2
```

---

## 5. System Boundary & Defense Matrix (表一：系統防禦矩陣表)

# 表一：系統資源調配、臨界邊界與防禦矩陣表 (Defense Matrix :: PG-MOD-17-COSMOS)

| 關鍵安全指標 (Key Metric) | 標稱標準 (Nominal) | 警報臨界點 (Warning) | 硬熔斷紅線 (Hard E-STOP) | 防禦阻尼 / 熔斷機制 (Defense SOP) | ASIL 等級 |
| :--- | :---: | :---: | :---: | :--- | :---: |
| **全域顯存佔用 (VRAM)** | <= 28.0 GB | 45.0 GB | >= 50.0 GB | 立即觸發 HARD_MELTDOWN 抱閘急停 | ASIL-D |
| **物理守恆漂移容差 (Drift)** | <= 0.05 (嚴格守恆) | 0.08 (幾何擾動) | > 0.15 (非物理幻覺) | 切換 1.35x 剛性幾何阻尼 / 阻斷非法軌跡 | ASIL-D |
| **SRAM 物理微內核延遲** | <= 1.85 us | 3.50 us | > 10.0 us | 換頁阻斷，強制回退靜態快取分配 | ASIL-D |
| **跨構型對齊維度 (OSCAR)** | 7~32 DoF | 48 DoF | > 64 DoF | 拒絕非標具身拓撲，切換降級流形空間 | ASIL-B |
| **自對弈閉環頻率 (Loop)** | 60 FPS (16.66 ms) | 45 FPS (22.2 ms) | < 30 FPS | 自動啟用 1.35x 平滑補償與物理狀態重置 | ASIL-B |
| **記憶體殘留清理 (ZDR)** | 0.000000 MB | > 0.0001 MB | 任何弱引用未置零 | 2-Pass (0xAA -> 0x00) 雙重物理覆寫 | ASIL-D |
| **WORM 存證防重放 (Nonce)** | 嚴格單調遞增 | 重複 Nonce 請求 | 雜湊值碰撞衝突 | 重放攻擊即刻攔截拋出 SecurityError | ASIL-D |


---

## 附錄：模組目錄拓撲與檔案指針清冊 (Directory Mapping)

```text
G:\我的雲端硬碟\260803_opencode\04_功能模組庫_Level2_Modules\cosmos_physical_sandbox\
│
├── 📜 README.md                                # 【首頁總綱】模組全景總綱 (Cosmos 3 物理自對弈 ✕ OSCAR 跨構型 ✕ 檔案結構詳細備註)
├── ⚙️ pyproject.toml                           # 【環境配置】Python 專案構建標準 (Python >=3.10, PyTorch, Triton 依賴宣告)
├── 📋 requirements.txt                         # 【依賴清單】生產環境核心相依套件 (torch, triton, pydantic, pyyaml, pytest)
├── 🛠️ act1_make_mod17_drawers.py               # 【第一動腳本】7 大標準抽屜骨架定錨腳本 (§3.4.40)
├── 🛠️ act2_write_mod17_specs.py                # 【第二動腳本】四圖一表規格白皮書先行落盤腳本 (§3.4.40)
│
├── 📂 docs/                                    # 【規格天卷抽屜】Step 1 頂層四圖一表架構白皮書抽屜 (§3.4.38)
│   ├── SPEC_17_Cosmos_Physical_Sandbox.md      # 滿血四圖一表白皮書 (含跨構型對弈流、拓撲圖、時序圖、狀態圖、熔斷圖與目錄映射)
│   ├── ARCHITECTURE_WHITEPAPER.md             # Cosmos 物理世界模型、跨具身自對弈與剛性阻尼架構白皮書
│   └── TABLE_01_DEFENSE_MATRIX.md             # 表一防禦矩陣 (物理漂移 0.15/50GB 顯存熔斷/1.35x 阻尼/ASIL-D 速查表)
│
├── 📂 diagrams/                                # 【好萊塢圖資抽屜】Mermaid 向量圖資原始碼抽屜 (好萊塢級高精渲染，0 cloneNode 異常)
│   ├── 01_system_topology.mmd                 # 圖一：Cosmos 物理對弈與 OSCAR 跨構型總體架構拓撲圖原始碼 (graph TD)
│   ├── 02_agent_sequence.mmd                  # 圖二：微秒級狀態展開與能量守恆檢驗時序圖原始碼 (sequenceDiagram)
│   ├── 03_fsm_state_machine.mmd               # 圖三：物理守恆到 1.35x 剛性阻尼躍遷狀態機原始碼 (stateDiagram-v2)
│   ├── 04_security_boundary.mmd               # 圖四：物理漂移、顯存 50GB 熔斷與安全邊界圖原始碼 (graph LR)
│   └── 05_defense_matrix_table.mmd            # 表一：系統資源調配與防禦矩陣圖資原始碼 (Markdown Table 向量)
│
├── 📂 src/                                     # 【代碼實體抽屜】Step 2 雙軌代碼雙核心生產實體抽屜
│   ├── __init__.py                             # 公開介面導出 (導出 CosmosSandboxRunner 外殼狀態機)
│   ├── runner.py                               # 軌道 A 外殼狀態機 (Phase 1~4 全生命週期看門狗、物理漂移偵測與 VRAM 警戒)
│   │                                           #   ├── _phase1_ingress (跨構型遙測 Ingress、Nonce 防重放與 50GB 顯存硬前檢)
│   │                                           #   ├── _phase2_staging (Pinned SRAM 零拷貝跨構型維度對齊與張量排程)
│   │                                           #   ├── _phase3_compute (Cosmos 3 自對弈滾動、物理守恆檢驗與 1.35x 阻尼仲裁)
│   │                                           #   └── _phase4_governance (2-Pass ZDR 物理覆寫清零與 WORM 存證簽發)
│   ├── kernels/                                # 底層硬體加速微內核抽屜 (Track B 硬體層)
│   │   ├── __init__.py                         # 算子導出
│   │   └── cosmos_sram_kernel.py               # 軌道 B 核心 1：Triton 物理守恆與流形投影微內核 (<= 1.85us SRAM)
│   └── engine/                                 # 跨構型自對弈引擎抽屜 (Track B 算法層)
│       ├── __init__.py                         # 引擎導出
│       └── oscar_cross_embodiment_engine.py    # 軌道 B 核心 2：OSCAR 跨構型動作映射、自對弈價值評估與物理漂移約束引擎
│
├── 📂 tests/                                   # 【雙驗收抽屜】Step 3 原子閉環四大門禁與 Step 4 黑盒任務驗收套件
│   ├── __init__.py                             # 測試套件導出
│   ├── task_spec.yaml                          # 【Step 4 邊界宣告】沙盒任務規格 (物理漂移容差 0.15、50GB 顯存紅線與混沌參數)
│   ├── test_cosmos_closure.py                  # 【Step 3 四大門禁】純 ASCII 英文單元測試 (§3.4.24)：
│   │                                           #   ├── [TEST 1] Nominal Physics Self-Play Latency (SRAM <= 1.85us)
│   │                                           #   ├── [TEST 2] 50GB Global VRAM Meltdown Trip (硬熔斷阻斷)
│   │                                           #   ├── [TEST 3] Physical Drift (>0.15) 1.35x Damping Jump (物理漂移阻尼跳轉)
│   │                                           #   └── [TEST 4] 2-Pass ZDR Memory Purge & WORM Receipt (物理覆寫與收執簽發)
│   └── run_test_task.py                        # 【Step 4 黑盒驗收】雙場景端到端驗收腳本：
│                                               #   ├── Scenario A: 50 輪名義物理自對弈連續穩定無漂移壓測 (VRAM < 50GB)
│                                               #   └── Scenario B: 極限混沌壓測 (重力顛倒/物理撕裂/顯存暴漲/重放攻擊熔斷)
│
└── 📂 assets/                                  # 【資產庫存抽屜】跨構型幾何配置、測試數據庫與 WORM 審計收執庫
    ├── README_ASSETS.md                        # 物理沙盒素材庫清冊說明書
    ├── embodiment_manifest.json                # OSCAR 雙足/四足/底盤關節拓撲與自由度對齊配置
    ├── nominal_selfplay_sample.json            # 符合能量守恆之名義物理自對弈時序樣本 (Baseline)
    ├── chaos_physics_violation_sample.json     # 能量發散與非物理漂移之故障注入樣本 (Trigger 1.35x Damping)
    └── 📂 audit_receipts/                      # WORM 不可篡改物理沙盒審計收執保險庫
        ├── .gitkeep                            # Git 0 位元組佔位保全標籤
        └── WORM-COSMOS-XXXXXXXXXXXX.json       # 物理清零 (0xAA->0x00) 與 Cosmos 驗收合格憑證
```
