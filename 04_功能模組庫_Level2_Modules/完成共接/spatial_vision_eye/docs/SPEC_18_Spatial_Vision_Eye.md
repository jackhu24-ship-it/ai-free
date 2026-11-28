# SPEC_18 :: Spatial Vision Brain Eye Specification
Full Spec-First Architecture Whitepaper (§3.4.38 & §3.4.40 Sovereign Constitution)

---

## 1. System Overall Topology Diagram (圖一：系統總體架構與拓撲圖)

```mermaid
graph TD
    subgraph Phase1 [Phase 1: Ingress and Camera Guard]
        CAM_INGRESS(Stereo RGB-D and LiDAR Point Cloud Ingress) --> NONCE_GUARD(Nonce and 50GB VRAM Guard)
        NONCE_GUARD --> SRAM_STAGING(Pinned Host-to-Device 3DGS SRAM Staging)
    end
    subgraph Level1 [Level 1: 1.85us 3DGS Triton Kernel]
        SRAM_STAGING --> TRITON_SPLAT(Triton 3DGS Gaussian Covariance Microkernel)
        TRITON_SPLAT --> SRAM_GUARD(Zero Bank Conflict SRAM Guard)
    end
    subgraph Level2 [Level 2: PointWorld Spatial Nexus]
        SRAM_GUARD --> SPATIAL_FIELD(PointWorld Continuous Spatial Field Engine)
        SPATIAL_FIELD --> OCCLUSION_DET(Occlusion and Depth Invariance Arbiter)
        OCCLUSION_DET --> GEOM_PREDICTOR(Real-time Geometric Hazard Predictor)
    end
    subgraph Phase3 [Phase 3: 1.35x Kinematic Damping Governor]
        GEOM_PREDICTOR --> DEPTH_CHK{Depth Residual Over 0.12m?}
        DEPTH_CHK -- Nominal --> DAMP_NOM(Nominal Damping 1.00x)
        DEPTH_CHK -- Violation --> DAMP_ACT(Active Damping Jump 1.35x)
        DAMP_NOM --> ACTUATION(Spatial Verified Actuation Stream)
        DAMP_ACT --> ACTUATION
    end
    subgraph Phase4 [Phase 4: ASIL-D Meltdown and ZDR Vault]
        ACTUATION --> VRAM_CHK{VRAM Over 50GB?}
        VRAM_CHK -- Yes --> HARD_ESTOP(ASIL-D Vision Hardware Meltdown E-STOP)
        VRAM_CHK -- No --> PURGE(2-Pass ZDR Bitwise Purge 0xAA to 0x00)
        PURGE --> WORM_VAULT(WORM Audit Receipt Engine PG-RECEIPT-EYE)
    end
```

---

## 2. Full Lifecycle Sequence Diagram (圖二：全生命週期時序圖)

```mermaid
sequenceDiagram
    autonumber
    actor Hardware as Stereo Vision / Point Cloud Sensors
    participant Sentinel as Ingress Sentinel (Phase 1)
    participant SRAM as Triton 3DGS Covariance Microkernel
    participant Engine as PointWorld Vision Engine
    participant Governor as 1.35x Damping Governor (Phase 3)
    participant Vault as 2-Pass ZDR & WORM Vault (Phase 4)

    Hardware->>Sentinel: Dispatch Stereo RGB-D Point Cloud Frame
    Sentinel->>Sentinel: Assert Ingress Nonce & VRAM (<50GB)
    Sentinel->>SRAM: Zero-Copy Load into Pinned L1 SRAM
    SRAM->>SRAM: Run Gaussian Splat Projection (Latency <= 1.85us)
    SRAM->>Engine: Stream 3DGS Covariance Tensor
    Engine->>Engine: Solve Continuous PointWorld Spatial Field
    Engine->>Governor: Emit Depth Residual & Occlusion Metric
    alt Depth Residual > 0.12m or High Visual Occlusion
        Governor->>Governor: Force Dynamic 1.35x Rigid Damping Jump
    else Nominal Clear Spatial Field
        Governor->>Governor: Maintain Nominal 1.00x Damping
    end
    Governor->>Hardware: Stream Spatial Grounded Action Commands
    Hardware->>Vault: Spatial Step Execution Finished
    Vault->>Vault: 2-Pass Bitwise Overwrite (0xAA -> 0x00)
    Vault-->>Hardware: Sign Monotonic Receipt (WORM-EYE-PASS)
```

---

## 3. Dynamic Values & Damping State Diagram (圖三：動態數值與阻尼狀態圖)

```mermaid
stateDiagram-v2
    [*] --> STATE_IDLE: System Boots & Stereo Intrinsics Checked
    STATE_IDLE --> STATE_INGRESS: RGB-D Point Cloud Verified (VRAM < 50GB)
    STATE_INGRESS --> STATE_3DGS_KERNEL: SRAM Latency <= 1.85us Verified
    STATE_3DGS_KERNEL --> STATE_DAMPED_THROTTLE: Depth Drift (>0.12m) or Occlusion (Damping = 1.35x)
    STATE_DAMPED_THROTTLE --> STATE_3DGS_KERNEL: Spatial Clearance Restored (<=0.04m)
    STATE_3DGS_KERNEL --> STATE_HARD_ESTOP: VRAM >= 50.0GB or Visual Rupture
    STATE_3DGS_KERNEL --> STATE_ZDR_PURGE: 3DGS Rendering Succeeded (Zero Occlusion)
    STATE_HARD_ESTOP --> STATE_ZDR_PURGE: ASIL-D Emergency Lock & Zeroize
    STATE_ZDR_PURGE --> [*]: Bitwise Clean (0x00) & WORM Sealed
```

---

## 4. Security Boundary & Meltdown Diagram (圖四：安全邊界與顯存熔斷圖)

```mermaid
graph LR
    subgraph Zone0 [Zone 0: Nominal Clear Field]
        N1(VRAM: 0.0 - 45.0 GB)
        N2(SRAM Latency: <= 1.85 us)
        N3(Depth Residual: <= 0.06 m)
        N4(Kinematic Damping: 1.00x)
    end
    subgraph Zone1 [Zone 1: Warning Occlusion Zone]
        T1(VRAM: 45.0 - 50.0 GB)
        T2(Depth Residual: 0.06 - 0.12 m)
        T3(Damping Jump: 1.35x Active)
    end
    subgraph Zone2 [Zone 2: ASIL-D Meltdown]
        M1(VRAM: >= 50.0 GB Hard E-STOP)
        M2(Depth Residual: > 0.12 m Rupture)
        M3(FTTI Lock: <= 50.0 ms)
        M4(2-Pass ZDR Purge)
    end
    Zone0 --> Zone1
    Zone1 --> Zone2
```

---

## 5. System Boundary & Defense Matrix (表一：系統防禦矩陣表)

# 表一：系統資源調配、臨界邊界與防禦矩陣表 (Defense Matrix :: PG-MOD-18-EYE)

| 關鍵安全指標 (Key Metric) | 標稱標準 (Nominal) | 警報臨界點 (Warning) | 硬熔斷紅線 (Hard E-STOP) | 防禦阻尼 / 熔斷機制 (Defense SOP) | ASIL 等級 |
| :--- | :---: | :---: | :---: | :--- | :---: |
| **全域顯存佔用 (VRAM)** | <= 28.0 GB | 45.0 GB | >= 50.0 GB | 立即觸發 HARD_MELTDOWN 抱閘急停 | ASIL-D |
| **空間深度漂移殘差** | <= 0.04 m (精準重建) | 0.08 m (輕度擾動) | > 0.12 m (盲區/遮擋) | 切換 1.35x 剛性幾何阻尼 / 凍結軌跡推進 | ASIL-D |
| **SRAM 3DGS 微內核延遲** | <= 1.85 us | 3.50 us | > 10.0 us | 換頁阻斷，強制回退靜態快取分配 | ASIL-D |
| **高斯潑濺點雲密度 (K-Pts)** | 50 - 200 K | 350 K | > 500 K | 觸發八叉樹動態降採樣保護顯存 | ASIL-B |
| **空間場更新頻率 (FPS)** | 60 FPS (16.66 ms) | 45 FPS (22.2 ms) | < 30 FPS | 自動啟用 1.35x 平滑阻尼與視角凍結 | ASIL-B |
| **記憶體殘留清理 (ZDR)** | 0.000000 MB | > 0.0001 MB | 任何弱引用未置零 | 2-Pass (0xAA -> 0x00) 雙重物理覆寫 | ASIL-D |
| **WORM 存證防重放 (Nonce)** | 嚴格單調遞增 | 重複 Nonce 請求 | 雜湊值碰撞衝突 | 重放攻擊即刻攔截拋出 SecurityError | ASIL-D |


---

## 附錄：模組目錄拓撲與檔案指針清冊 (Directory Mapping)

```text
G:\我的雲端硬碟\260803_opencode\04_功能模組庫_Level2_Modules\spatial_vision_eye\
│
├── 📜 README.md                                # 【首頁總綱】模組全景總綱 (PointWorld 3DGS ✕ 空間視覺之眼 ✕ 檔案結構詳細備註)
├── ⚙️ pyproject.toml                           # 【環境配置】Python 專案構建標準 (Python >=3.10, PyTorch, Triton 依賴宣告)
├── 📋 requirements.txt                         # 【依賴清單】生產環境核心相依套件 (torch, triton, pydantic, pyyaml, pytest)
├── 🛠️ act1_make_mod18_drawers.py               # 【第一動腳本】7 大標準抽屜骨架定錨腳本 (§3.4.40)
├── 🛠️ act2_write_mod18_specs.py                # 【第二動腳本】四圖一表規格白皮書先行落盤腳本 (§3.4.40)
│
├── 📂 docs/                                    # 【規格天卷抽屜】Step 1 頂層四圖一表架構白皮書抽屜 (§3.4.38)
│   ├── SPEC_18_Spatial_Vision_Eye.md           # 滿血四圖一表白皮書 (含 3DGS 點雲流、拓撲圖、時序圖、狀態圖、熔斷圖與目錄映射)
│   ├── ARCHITECTURE_WHITEPAPER.md             # PointWorld 空間視覺幾何、3DGS 高斯潑濺與剛性阻尼架構白皮書
│   └── TABLE_01_DEFENSE_MATRIX.md             # 表一防禦矩陣 (深度漂移 0.12m/50GB 顯存熔斷/1.35x 阻尼/ASIL-D 速查表)
│
├── 📂 diagrams/                                # 【好萊塢圖資抽屜】Mermaid 向量圖資原始碼抽屜 (好萊塢級高精渲染，0 cloneNode 異常)
│   ├── 01_system_topology.mmd                 # 圖一：3DGS 空間視覺之眼與 PointWorld 總體架構拓撲圖原始碼 (graph TD)
│   ├── 02_agent_sequence.mmd                  # 圖二：微秒級點雲高斯投影與深度幾何仲裁時序圖原始碼 (sequenceDiagram)
│   ├── 03_fsm_state_machine.mmd               # 圖三：空間遮擋檢驗到 1.35x 剛性阻尼躍遷狀態機原始碼 (stateDiagram-v2)
│   ├── 04_security_boundary.mmd               # 圖四：深度殘差、顯存 50GB 熔斷與安全邊界圖原始碼 (graph LR)
│   └── 05_defense_matrix_table.mmd            # 表一：系統資源調配與防禦矩陣圖資原始碼 (Markdown Table 向量)
│
├── 📂 src/                                     # 【代碼實體抽屜】Step 2 雙軌代碼雙核心生產實體抽屜
│   ├── __init__.py                             # 公開介面導出 (導出 SpatialVisionEyeRunner 外殼狀態機)
│   ├── runner.py                               # 軌道 A 外殼狀態機 (Phase 1~4 全生命週期看門狗、深度遮擋監控與 VRAM 警戒)
│   │                                           #   ├── _phase1_ingress (RGB-D 點雲 Ingress、Nonce 防重放與 50GB 顯存硬前檢)
│   │                                           #   ├── _phase2_staging (Pinned SRAM 零拷貝高斯協方差矩陣與點雲排程)
│   │                                           #   ├── _phase3_compute (PointWorld 空間場求解、幾何碰撞檢驗與 1.35x 阻尼仲裁)
│   │                                           #   └── _phase4_governance (2-Pass ZDR 物理覆寫清零與 WORM 存證簽發)
│   ├── kernels/                                # 底層硬體加速微內核抽屜 (Track B 硬體層)
│   │   ├── __init__.py                         # 算子導出
│   │   └── gaussian_splat_kernel.py            # 軌道 B 核心 1：Triton 3DGS 高斯協方差投影微內核 (<= 1.85us SRAM)
│   └── engine/                                 # 空間視覺大腦引擎抽屜 (Track B 算法層)
│       ├── __init__.py                         # 引擎導出
│       └── pointworld_vision_engine.py         # 軌道 B 核心 2：PointWorld 空間遮擋判定、深度一致性仲裁與幾何預警引擎
│
├── 📂 tests/                                   # 【雙驗收抽屜】Step 3 原子閉環四大門禁與 Step 4 黑盒任務驗收套件
│   ├── __init__.py                             # 測試套件導出
│   ├── task_spec.yaml                          # 【Step 4 邊界宣告】視覺空間任務規格 (深度殘差 0.12m、50GB 顯存紅線與混沌參數)
│   ├── test_eye_closure.py                     # 【Step 3 四大門禁】純 ASCII 英文單元測試 (§3.4.24)：
│   │                                           #   ├── [TEST 1] Nominal 3DGS Projection Latency (SRAM <= 1.85us)
│   │                                           #   ├── [TEST 2] 50GB Global VRAM Meltdown Trip (硬熔斷阻斷)
│   │                                           #   ├── [TEST 3] Spatial Occlusion / Depth Drift (>0.12m) 1.35x Damping Jump
│   │                                           #   └── [TEST 4] 2-Pass ZDR Memory Purge & WORM Receipt (物理覆寫與收執簽發)
│   └── run_test_task.py                        # 【Step 4 黑盒驗收】雙場景端到端驗收腳本：
│                                               #   ├── Scenario A: 50 輪名義空間點雲連續穩定無漂移壓測 (VRAM < 50GB)
│                                               #   └── Scenario B: 極限混沌壓測 (深度暴盲/空間撕裂/顯存暴漲/重放攻擊熔斷)
│
└── 📂 assets/                                  # 【資產庫存抽屜】相機幾何外參、測試數據庫與 WORM 審計收執庫
    ├── README_ASSETS.md                        # 空間視覺素材庫清冊說明書
    ├── camera_extrinsics_calib.json            # 雙目立體相機內外參標定與點雲投影矩陣
    ├── nominal_pointcloud_sample.json          # 名義無遮擋空間點雲樣本 (Baseline)
    ├── chaos_occlusion_sample.json             # 深度突變與空間遮擋之故障注入樣本 (Trigger 1.35x Damping)
    └── 📂 audit_receipts/                      # WORM 不可篡改空間視覺審計收執保險庫
        ├── .gitkeep                            # Git 0 位元組佔位保全標籤
        └── WORM-EYE-XXXXXXXXXXXX.json          # 物理清零 (0xAA->0x00) 與視覺驗收合格憑證
```
