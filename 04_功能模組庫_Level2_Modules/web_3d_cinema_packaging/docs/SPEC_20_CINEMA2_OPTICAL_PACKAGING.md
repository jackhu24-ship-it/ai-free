# SPEC_20 :: High-Fidelity Cinematic Studio & Optical Packaging Specification
Full Spec-First Architecture Whitepaper (§3.4.38, §3.4.40 & §3.4.44 Sovereign Constitution)

---

## 1. System Overall Topology Diagram (圖一：系統總體架構與拓撲圖)
```mermaid
graph TD
    subgraph IngressLayer ["Phase 1: Ingress & Nonce Sentinel"]
        COMMAND("Commander / Optical Packaging Task Spec Ingress") --> NONCE("Nonce & VRAM Pre-check Guard")
        NONCE --> STAGING("Pinned Memory Optical Staging")
    end
    subgraph Packaging_Engine ["Level 1: Cinema Packaging Nexus"]
        STAGING --> IBL_LOADER("IBL Deep-Space HDR Skybox Loader")
        IBL_LOADER --> NORMAL_GEN("Procedural Armor Normal & Rivet Synthesizer")
        NORMAL_GEN --> AUDIO_SYNTH("Web Audio Sub-bass & Fly-by Doppler Engine")
    end
    subgraph SRAM_Microkernel ["Level 2: 1.85us Optical Budget Kernel"]
        AUDIO_SYNTH --> TRITON_POSTFX("Triton Fused Optical PostFX Microkernel")
        TRITON_POSTFX --> BLOOM_GUARD("Unreal Bloom & DoF Latency Watchdog <=1.85us")
    end
    subgraph DampingGovernor ["Phase 3: 1.35x Kinematic Damping Governor"]
        BLOOM_GUARD --> OVERLOAD_CHK{"Dynamic Jitter or Shader Load > 85%?"}
        OVERLOAD_CHK -- "Nominal (Smooth)" --> DAMP_NOM("Nominal Damping 1.00x")
        OVERLOAD_CHK -- "Violation (Jitter)" --> DAMP_ACT("Active Damping Jump 1.35x")
        DAMP_NOM --> WEBGL_STREAM("High-Fidelity 60 FPS Render Stream")
        DAMP_ACT --> WEBGL_STREAM
    end
    subgraph PhysicalSafety ["Phase 4: ASIL-D Meltdown & ZDR Vault"]
        WEBGL_STREAM --> VRAM_MONITOR{"VRAM >= 50GB?"}
        VRAM_MONITOR -- "Yes" --> HARD_ESTOP("ASIL-D Hardware E-STOP & Power Brake")
        VRAM_MONITOR -- "No" --> RECORDER("Lossless MediaRecorder .webm Export")
        RECORDER --> PURGE("2-Pass ZDR Bitwise Purge 0xAA to 0x00")
        PURGE --> WORM_VAULT("WORM Audit Receipt Engine PG-RECEIPT-CINEMA2")
    end
```

---

## 2. Full Lifecycle Sequence Diagram (圖二：全生命週期時序圖)
```mermaid
sequenceDiagram
    autonumber
    actor Commander as 🎖️ Supreme Commander / Director
    participant Sentinel as Ingress Sentinel (Phase 1)
    participant Packager as Optical Packaging Engine
    participant Kernel as Triton Optical Budget Kernel
    participant WebGL as WebGL / MediaRecorder Stream
    participant Governor as 1.35x Damping Governor (Phase 3)
    participant Vault as 2-Pass ZDR & WORM Vault (Phase 4)

    Commander->>Sentinel: Dispatch High-Fidelity Packaging Spec
    Sentinel->>Sentinel: Assert Ingress Nonce & VRAM (<50GB)
    Sentinel->>Packager: Forward Sanitized Packaging Pipeline
    Packager->>Kernel: Query Microsecond PostFX Budget
    Kernel->>Kernel: Compute Shader Scheduling (Latency <= 1.85us)
    Kernel-->>Packager: PostFX Budget Cleared (<1.85us)
    Packager->>WebGL: Drive IBL Reflection, Normal Detailing & Web Audio
    WebGL->>Governor: Stream Frame Telemetry & Shader Load
    alt Shader Load > 85% or Dynamic Jitter Detected
        Governor->>Governor: Force Dynamic 1.35x Rigid Damping Jump
    else Nominal High-Fidelity Trajectory
        Governor->>Governor: Maintain Nominal 1.00x Damping
    end
    Governor->>Commander: Download Lossless Epic WebM Video (60 FPS)
    Commander->>Vault: Render Cycle Complete & Trigger Purge
    Vault->>Vault: 2-Pass Bitwise Overwrite (0xAA -> 0x00)
    Vault-->>Commander: Sign Monotonic Receipt (WORM-CINEMA2-PASS)
```

---

## 3. Dynamic Values & Damping State Diagram (圖三：動態數值與阻尼狀態圖)
```mermaid
stateDiagram-v2
    [*] --> STATE_STANDBY: System Boots & Packaging Pre-check
    STATE_STANDBY --> STATE_IBL_STAGE: T=0.0s (IBL Skybox Loaded)
    STATE_IBL_STAGE --> STATE_NORMAL_STAGE: T=5.0s (Procedural Rivet Normal Mapped)
    STATE_NORMAL_STAGE --> STATE_BLOOM_STAGE: T=10.0s (Unreal Bloom & DoF Engaged)
    STATE_BLOOM_STAGE --> STATE_AUDIO_STAGE: T=15.0s (Web Audio Doppler Synthesized)
    STATE_AUDIO_STAGE --> STATE_RECORD_FINISH: T=20.0s (MediaRecorder Stream Flushed)

    state "Safety Damping State" as DampingState {
        NominalDamping: Damping Scalar 1.00x
        RigidDamping: Damping Scalar 1.35x
        NominalDamping --> RigidDamping: High Dynamic Jitter / Shader Load > 85%
        RigidDamping --> NominalDamping: Optical Trajectory Restored
    }

    STATE_RECORD_FINISH --> STATE_HARD_ESTOP: VRAM >= 50.0GB Detected
    STATE_RECORD_FINISH --> STATE_ZDR_PURGE: 60 FPS Exported Successfully
    STATE_HARD_ESTOP --> STATE_ZDR_PURGE: Emergency Brake & Zeroize
    STATE_ZDR_PURGE --> [*]: Bitwise Clean (0x00) & WORM Sealed
```

---

## 4. Security Boundary & Meltdown Diagram (圖四：安全邊界與顯存熔斷圖)
```mermaid
graph LR
    subgraph Zone0_Nominal ["Zone 0: Nominal Zone"]
        N1("VRAM: 0.0 - 45.0 GB")
        N2("Kernel Latency: <= 1.85 us")
        N3("Frame Rate: 60 FPS Solid")
        N4("Kinematic Damping: 1.00x")
    end
    subgraph Zone1_Throttle ["Zone 1: Throttle Zone"]
        T1("VRAM: 45.0 - 50.0 GB")
        T2("Frame Jitter: 55 - 59 FPS")
        T3("Damping Jump: 1.35x Active")
    end
    subgraph Zone2_Meltdown ["Zone 2: ASIL-D Meltdown"]
        M1("VRAM: >= 50.0 GB Hard E-STOP")
        M2("FTTI Lock: <= 50.0 ms")
        M3("Emergency Power Cut")
        M4("2-Pass ZDR Purge")
    end
    Zone0_Nominal --> Zone1_Throttle
    Zone1_Throttle --> Zone2_Meltdown
```

---

## 5. System Boundary & Defense Matrix (表一：系統防禦矩陣表)
# 表一：系統資源調配、臨界邊界與防禦矩陣表 (Defense Matrix :: PG-MOD-20-CINEMA2)

| 關鍵安全指標 (Key Metric) | 標稱標準 (Nominal) | 警報臨界點 (Warning) | 硬熔斷紅線 (Hard E-STOP) | 防禦阻尼 / 熔斷機制 (Defense SOP) | ASIL 等級 |
| :--- | :---: | :---: | :---: | :--- | :---: |
| **後處理算子排程延遲** | <= 1.85 us | 2.50 us | > 5.00 us | 換頁阻斷，強制回退 CPU 向量化算子 | ASIL-D |
| **全域顯存佔用 (VRAM)** | <= 32.0 GB | 45.0 GB | >= 50.0 GB | 立即觸發 HARD_MELTDOWN 抱閘鎖死 | ASIL-D |
| **動態光學著色過載** | <= 45.0 Nm | 70.0 Nm | > 85.0 Nm | 切換 1.35x 剛性幾何阻尼 / ASIL-D 抱閘斷電 | ASIL-D |
| **單一 HTML 攝影棚體積** | <= 5.0 MB | 8.0 MB | >= 12.0 MB | 頂點 Quantization 壓縮並剔除多餘幾何 | ASIL-B |
| **渲染導出幀率 (FPS)** | 60 FPS (16.66 ms) | 55 FPS (18.1 ms) | < 30 FPS | 動態跳幀補償，保證時間軸硬同調 | ASIL-B |
| **記憶體殘留清理 (ZDR)** | 0.000000 MB | > 0.0001 MB | 任何弱引用未置零 | 2-Pass (0xAA -> 0x00) 雙重物理覆寫 | ASIL-D |
| **WORM 存證防重放 (Nonce)** | 嚴格單調遞增 | 重複 Nonce 請求 | 雜湊值碰撞衝突 | 重放攻擊即刻攔截拋出 SecurityError | ASIL-D |


---

## 附錄：模組目錄拓撲與檔案指針清冊 (Directory Mapping)
```text
G:\我的雲端硬碟\260803_opencode\04_功能模組庫_Level2_Modules\web_3d_cinema_packaging\
│
├── 📜 README.md                                # 【首頁總綱】模組全景總綱 (好萊塢擬真包裝 ✕ IBL光照 ✕ 法線做舊 ✕ 檔案結構備註)
├── ⚙️ pyproject.toml                           # 【環境配置】Python 專案構建標準 (Python >=3.10, PyTorch, Triton 依賴宣告)
├── 📋 requirements.txt                         # 【依賴清單】生產環境核心相依套件 (torch, triton, pydantic, pyyaml, pytest)
├── 🛠️ act1_make_mod20_drawers.py               # 【第一動腳本】7 大標準抽屜骨架定錨腳本 (§3.4.40)
├── 🛠️ act2_write_mod20_specs.py                # 【第二動腳本】四圖一表規格白皮書先行落盤腳本 (§3.4.40)
│
├── 📂 docs/                                    # 【規格天卷抽屜】Step 1 頂層四圖一表架構白皮書抽屜 (§3.4.38)
│   ├── SPEC_20_CINEMA2_OPTICAL_PACKAGING.md   # 滿血四圖一表白皮書 (含光學管線拓撲、時序圖、狀態圖、熔斷圖與目錄映射)
│   ├── ARCHITECTURE_WHITEPAPER.md             # 車規級 WebGL 擬真微表面、IBL 環境光學與 Web Audio 架構白皮書
│   └── TABLE_01_DEFENSE_MATRIX.md             # 表一防禦矩陣 (50GB 熔斷/1.85us 算子邊界/1.35x 阻尼/ASIL-D 速查表)
│
├── 📂 diagrams/                                # 【好萊塢圖資抽屜】Mermaid 向量圖資原始碼抽屜 (好萊塢級高精渲染，0 cloneNode 異常)
│   ├── 01_system_topology.mmd                 # 圖一：極致擬真光學包裝與四階段拓撲圖原始碼 (graph TD)
│   ├── 02_director_sequence.mmd               # 圖二：全生命週期時序與無損捕捉時序圖原始碼 (sequenceDiagram)
│   ├── 03_fsm_state_machine.mmd               # 圖三：動態光學濾鏡與 1.35x 剛性阻尼狀態機圖原始碼 (stateDiagram-v2)
│   ├── 04_security_boundary.mmd               # 圖四：ASIL-D 顯存硬熔斷、延遲防護與安全邊界圖原始碼 (graph LR)
│   └── 05_defense_matrix_table.mmd            # 表一：系統防禦矩陣圖資原始碼 (Markdown Table 向量)
│
├── 📂 src/                                     # 【代碼實體抽屜】Step 2 雙軌代碼雙核心生產實體抽屜
│   ├── __init__.py                             # 公開介面導出 (導出 CinemaPackagingRunner 外殼狀態機)
│   ├── runner.py                               # 軌道 A 外殼狀態機 (Phase 1~4 全生命週期守護、Nonce 巡檢、VRAM 監控與看門狗)
│   │                                           #   ├── _phase1_ingress (光學配置 Ingress Nonce 驗證與 50GB 顯存硬前檢)
│   │                                           #   ├── _phase2_staging (IBL 星雲光照緩存、法線貼圖與音訊樣本原位排程)
│   │                                           #   ├── _phase3_compute (<=1.85us 光學預算計算與 1.35x 剛性阻尼動態仲裁)
│   │                                           #   └── _phase4_governance (2-Pass ZDR 物理覆寫清零與 WORM 存證簽發)
│   ├── kernels/                                # 底層硬體加速微內核抽屜 (Track B 硬體層)
│   │   ├── __init__.py                         # 算子公開導出
│   │   └── optical_budget_kernel.py            # 軌道 B 核心 1：Triton/CPU 微秒級後處理預算與顯存看門狗算子 (<= 1.85us)
│   └── engine/                                 # 光學擬真包裝引擎抽屜 (Track B 算法層)
│       ├── __init__.py                         # 引擎公開導出
│       ├── optical_fx_engine.py                # 軌道 B 核心 2：IBL 環境光學、Unreal Bloom 泛光與 DoF 景深虛化引擎
│       └── audio_spatial_engine.py             # 軌道 B 核心 3：Web Audio 次低音引擎轟鳴與都卜勒戰機呼嘯合成引擎
│
├── 📂 tests/                                   # 【雙驗收抽屜】Step 3 原子閉環四大門禁與 Step 4 黑盒任務驗收套件
│   ├── __init__.py                             # 測試套件導出
│   ├── task_spec.yaml                          # 【Step 4 邊界宣告】黑盒任務規格、50GB 抱閘門檻與混沌注入參數配置
│   ├── test_cinema2_closure.py                 # 【Step 3 四大門禁】純 ASCII 英文單元測試 (§3.4.24)：
│   │                                           #   ├── [TEST 1] Nominal Optical Budget Latency Check (<= 1.85us)
│   │                                           #   ├── [TEST 2] 50GB Global VRAM Meltdown Trip (硬熔斷阻斷)
│   │                                           #   ├── [TEST 3] Overload Shader Jitter (>85Nm) 1.35x Damping Jump
│   │                                           #   └── [TEST 4] 2-Pass ZDR Memory Purge & WORM Receipt (物理覆寫銷毀)
│   └── run_test_task.py                        # 【Step 4 黑盒驗收】雙場景端到端驗收腳本：
│                                               #   ├── Scenario A: 黃金基準名義 60 FPS 光學後處理壓測 (50 Runs 連續穩定)
│                                               #   └── Scenario B: 極限混沌故障注入壓測 (著色器崩潰/顯存暴衝/顯存熔斷)
│
└── 📂 assets/                                  # 【資產庫存抽屜】多媒體資產、配置參數庫與 WORM 審計收執庫
    ├── README_ASSETS.md                        # 電影素材庫清冊說明書
    ├── cinema2_packaging_config.json           # 攝影棚解析度、4K 鉚釘法線參數、音訊採樣率與常數定義
    ├── nominal_optical_sample.json             # 60 FPS 名義光學後處理基準樣本 (Baseline)
    ├── chaos_optical_sample.json               # 極限混沌顯存注入與著色器過載故障樣本 (>50GB 觸發源)
    └── 📂 audit_receipts/                      # WORM 不可篡改導演審計收執保險庫
        ├── .gitkeep                            # Git 0 位元組佔位保全標籤
        └── WORM-CINEMA2-XXXXXXXXXXXX.json      # 物理清零 (0xAA->0x00) 與 60 FPS 成片導出之收執憑證
```
