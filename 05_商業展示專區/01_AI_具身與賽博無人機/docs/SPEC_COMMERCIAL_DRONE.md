# SPEC :: Commercial Cyber Drone 3D Showcase Specification
Full Spec-First Architecture Whitepaper (§3.4.38, §3.4.40 & Dual-Front Commercial Doctrine)

---

## 1. System Overall Topology Diagram (圖一：系統總體架構與拓撲圖)
```mermaid
graph TD
    subgraph IngressLayer ["Phase 1: Commercial Ingress Sentinel"]
        CLIENT("Enterprise Client / Showcase Ingress") --> AUTH_CHK("Nonce & Safety Pre-check Guard")
        AUTH_CHK --> STAGING("Pinned Memory Asset Staging")
    end
    subgraph Drone_Engine ["Level 1: Cyber Drone Packaging Nexus"]
        STAGING --> CARBON_GEN("Procedural Carbon-Fiber Normal Synthesizer")
        CARBON_GEN --> ROTOR_SYS("Quad-Rotor Aerodynamics & Ion Trail Engine")
        ROTOR_SYS --> AUDIO_SYNTH("Web Audio Turbine Drone Synthesizer")
    end
    subgraph SRAM_Microkernel ["Level 2: 1.85us Drone Render Budget Kernel"]
        AUDIO_SYNTH --> TRITON_DRONE("Triton Fused Drone Geometry Microkernel")
        TRITON_DRONE --> FRAME_GUARD("60 FPS Latency & VRAM Watchdog <=1.85us")
    end
    subgraph DampingGovernor ["Phase 3: 1.35x Kinematic Damping Governor"]
        FRAME_GUARD --> OVERLOAD_CHK{"Interactive Jitter or Geometry Surge > 85%?"}
        OVERLOAD_CHK -- "Nominal (Smooth)" --> DAMP_NOM("Nominal Damping 1.00x")
        OVERLOAD_CHK -- "Violation (Jitter)" --> DAMP_ACT("Active Damping Jump 1.35x")
        DAMP_NOM --> WEB_STUDIO("Single-File Web Studio Display")
        DAMP_ACT --> WEB_STUDIO
    end
    subgraph PhysicalSafety ["Phase 4: ASIL-D Meltdown & ZDR Vault"]
        WEB_STUDIO --> VRAM_MONITOR{"VRAM >= 50GB?"}
        VRAM_MONITOR -- "Yes" --> HARD_ESTOP("ASIL-D Hardware E-STOP & Power Cut")
        VRAM_MONITOR -- "No" --> RECORDER("Lossless MediaRecorder 60 FPS Export")
        RECORDER --> PURGE("2-Pass ZDR Bitwise Purge 0xAA to 0x00")
        PURGE --> WORM_VAULT("WORM Commercial Audit Receipt PG-RECEIPT-DRONE")
    end
```

---

## 2. Full Lifecycle Sequence Diagram (圖二：全生命週期時序圖)
```mermaid
sequenceDiagram
    autonumber
    actor Client as 💼 Enterprise Client / Investor
    participant Gateway as Commercial Ingress Sentinel
    participant Engine as Cyber Drone Packaging Engine
    participant Kernel as Triton Drone Render Kernel
    participant WebStudio as 3D Web Studio (index.html)
    participant Governor as 1.35x Damping Governor
    participant Vault as 2-Pass ZDR & WORM Vault

    Client->>Gateway: Open 3D Showcase Link (Instant Zero-Install)
    Gateway->>Gateway: Verify Nonce & VRAM Pre-check (<50GB)
    Gateway->>Engine: Stream Carbon-Fiber Assets & Flight Profile
    Engine->>Kernel: Request Rotor & Mesh Compute Budget
    Kernel->>Kernel: Compute Fused Matrix Load (Latency <= 1.85us)
    Kernel-->>Engine: Budget Cleared (<1.85us Solid 60 FPS)
    Engine->>WebStudio: Stream 3D Drone, Ion Bloom & Turbine Sound
    WebStudio->>Governor: Monitor User Gesture & Shader Jitter
    alt Gesture Spike or Heavy Mesh Load
        Governor->>Governor: Trip Active 1.35x Rigid Damping Jump
    else Nominal Smooth Inspection
        Governor->>Governor: Maintain Smooth 1.00x Damping
    end
    WebStudio->>Client: Instant 60 FPS Inspection & One-Click Video Download
    Client->>Vault: Session Complete & Clean Memory
    Vault->>Vault: 2-Pass Bitwise Overwrite (0xAA -> 0x00)
    Vault-->>Client: Issue Signed Commercial Receipt (WORM-DRONE-PASS)
```

---

## 3. Dynamic Values & Damping State Diagram (圖三：動態數值與阻尼狀態圖)
```mermaid
stateDiagram-v2
    [*] --> STATE_STANDBY: Single HTML5 Loaded & Pre-check Cleared
    STATE_STANDBY --> STATE_ROTATING: Mouse Drag / 360 Degree Macro Inspection
    STATE_ROTATING --> STATE_ROTOR_ACCEL: Click 'Boost Thruster' / Turbine Spool Up
    STATE_ROTOR_ACCEL --> STATE_RECORDING: Click 'Export 60 FPS Commercial Video'
    STATE_RECORDING --> STATE_EXPORT_FINISH: 10s Lossless WebM Video Flushed

    state "Safety Damping State" as DampingState {
        NominalDamping: Damping Scalar 1.00x
        RigidDamping: Damping Scalar 1.35x
        NominalDamping --> RigidDamping: Rapid Viewport Drag or Load > 85%
        RigidDamping --> NominalDamping: Viewport Restored to Smooth Rest
    }

    STATE_EXPORT_FINISH --> STATE_HARD_ESTOP: VRAM >= 50.0GB Detected
    STATE_EXPORT_FINISH --> STATE_ZDR_PURGE: Download Successful & Memory Purged
    STATE_HARD_ESTOP --> STATE_ZDR_PURGE: Emergency Brake & Zeroize
    STATE_ZDR_PURGE --> [*]: Bitwise Zeroized (0x00) & WORM Sealed
```

---

## 4. Security Boundary & Meltdown Diagram (圖四：安全邊界與顯存熔斷圖)
```mermaid
graph LR
    subgraph Zone0_Nominal ["Zone 0: Commercial Nominal Zone"]
        N1("VRAM: 0.0 - 45.0 GB")
        N2("Kernel Latency: <= 1.85 us")
        N3("Rendering: Solid 60 FPS")
        N4("Kinematic Damping: 1.00x")
    end
    subgraph Zone1_Throttle ["Zone 1: Load Throttle Zone"]
        T1("VRAM: 45.0 - 50.0 GB")
        T2("Jitter Margin: 55 - 59 FPS")
        T3("Damping Jump: 1.35x Active")
    end
    subgraph Zone2_Meltdown ["Zone 2: ASIL-D Meltdown Hard Stop"]
        M1("VRAM: >= 50.0 GB Hard E-STOP")
        M2("FTTI Lock: <= 50.0 ms")
        M3("Power Cut & Tab Lockdown")
        M4("2-Pass ZDR Purge")
    end
    Zone0_Nominal --> Zone1_Throttle
    Zone1_Throttle --> Zone2_Meltdown
```

---

## 5. System Boundary & Defense Matrix (表一：系統防禦矩陣表)
# 表一：商業展示系統資源調配、臨界邊界與防禦矩陣表 (Defense Matrix :: Commercial Drone)

| 關鍵安全指標 (Key Metric) | 標稱標準 (Nominal) | 警報臨界點 (Warning) | 硬熔斷紅線 (Hard E-STOP) | 防禦阻尼 / 熔斷機制 (Defense SOP) | ASIL 等級 |
| :--- | :---: | :---: | :---: | :--- | :---: |
| **旋翼與網格微內核延遲** | <= 1.85 us | 2.50 us | > 5.00 us | 換頁阻斷，強制回退 CPU 向量化算子 | ASIL-D |
| **全域顯存佔用 (VRAM)** | <= 32.0 GB | 45.0 GB | >= 50.0 GB | 立即觸發 HARD_MELTDOWN 抱閘鎖死 | ASIL-D |
| **動態互動手勢過載** | <= 45.0 Nm | 70.0 Nm | > 85.0 Nm | 啟動 1.35x 剛性阻尼，平滑鏡頭劇烈震動 | ASIL-D |
| **單一 HTML 展廳體積** | <= 5.0 MB | 8.0 MB | >= 12.0 MB | 頂點 Quantization 壓縮並剔除多餘幾何 | ASIL-B |
| **展示成片導出幀率** | 60 FPS (16.66 ms) | 55 FPS (18.1 ms) | < 30 FPS | 動態跳幀補償，保證時間軸硬同調 | ASIL-B |
| **記憶體殘留清理 (ZDR)** | 0.000000 MB | > 0.0001 MB | 任何弱引用未置零 | 2-Pass (0xAA -> 0x00) 雙重物理覆寫 | ASIL-D |
| **防重放攻擊防護 (Nonce)** | 嚴格單調遞增 | 重複 Nonce 請求 | 雜湊值碰撞衝突 | 重放攻擊即刻攔截拋出 SecurityError | ASIL-D |


---

## 附錄：模組目錄拓撲與檔案指針清冊 (Directory Mapping)
```text
G:\我的雲端硬碟\260803_opencode\05_商業展示專區\01_AI_具身與賽博無人機\
│
├── 📜 README.md                                # 【展台總綱】商業賣點、B2B 提案簡介與全域檔案結構備註清冊
├── ⚙️ pyproject.toml                           # 【環境配置】Python 專案構建標準 (Python >=3.10, PyTorch, Triton 宣告)
├── 📋 requirements.txt                         # 【依賴清單】生產環境核心相依套件 (torch, triton, pydantic, pyyaml, pytest)
├── 🛠️ act1_make_drone_drawers.py               # 【第一動腳本】商業展台標準抽屜拓撲定錨腳本 (§3.4.40)
├── 🛠️ act2_write_drone_specs.py                # 【第二動腳本】商業白皮書與四圖一表規格先行落盤腳本 (§3.4.40)
│
├── 📂 docs/                                    # 【商業天卷抽屜】Step 1 頂層商業規格與採購提案書抽屜
│   ├── SPEC_COMMERCIAL_DRONE.md               # 商業級四圖一表白皮書 (產品管線拓撲/展示時序/FSM狀態/ASIL-D安全邊界)
│   ├── B2B_PURCHASE_PROPOSAL.md                # 企業客戶與投資人專用：降本增效商業解決方案與採購報價矩陣
│   └── TABLE_01_DEFENSE_MATRIX.md             # 表一：商業展示系統防禦矩陣 (50GB 熔斷/60FPS 幀預算/1.35x 阻尼速查表)
│
├── 📂 diagrams/                                # 【好萊塢圖資抽屜】Mermaid 向量圖資原始碼 (純圓弧標籤，0 cloneNode 報錯)
│   ├── 01_system_topology.mmd                 # 圖一：賽博無人機 3D 渲染與展示管線拓撲圖原始碼 (graph TD)
│   ├── 02_director_sequence.mmd               # 圖二：全生命週期時序與 60 FPS 錄影導出時序圖原始碼 (sequenceDiagram)
│   ├── 03_fsm_state_machine.mmd               # 圖三：動態互動狀態機 (旋轉/開艙/推進器加速 stateDiagram-v2)
│   ├── 04_security_boundary.mmd               # 圖四：ASIL-D 顯存硬熔斷與防護隔離圖原始碼 (graph LR)
│   └── 05_defense_matrix_table.mmd            # 表一：系統防禦矩陣圖資原始碼 (Markdown Table 向量)
│
├── 📂 src/                                     # 【代碼實體抽屜】Step 2 雙軌代碼雙核心生產實體抽屜
│   ├── __init__.py                             # 公開介面導出 (導出 CommercialDroneRunner 外殼狀態機)
│   ├── runner.py                               # 軌道 A 外殼狀態機 (Phase 1~4 全生命週期守護、Nonce 巡檢、VRAM 監控與看門狗)
│   ├── kernels/                                # 底層硬體加速微內核抽屜 (Track B 硬體層)
│   │   ├── __init__.py                         # 算子公開導出
│   │   └── drone_render_kernel.py              # 軌道 B 核心 1：Triton/CPU 微秒級旋翼與機身張量運算 (<= 1.85us)
│   └── engine/                                 # 商業展示引擎抽屜 (Track B 算法層)
│       ├── __init__.py                         # 引擎公開導出
│       ├── drone_model_engine.py               # 軌道 B 核心 2：賽博概念無人機幾何生成、碳纖維微表面與旋翼調度引擎
│       └── commercial_web_compiler.py          # 軌道 B 核心 3：單一 HTML5 商業展廳編譯器 (零依賴、即開即展示)
│
├── 📂 web_studio/                              # 【商業展示門戶抽屜】企業客戶與投資人直接打開的 3D 展廳
│   ├── index.html                              # 👑【展示核心】單一獨立 3D 互動攝影棚 (碳纖維裝甲/微距景深/一鍵成片)
│   └── run_drone_studio.bat                    # 🚀【雙擊即開】Windows 一鍵全螢幕啟動批次檔 (零安裝、零配置)
│
├── 📂 tests/                                   # 【雙驗收抽屜】Step 3 原子閉環四大門禁與 Step 4 黑盒任務驗收套件
│   ├── __init__.py                             # 測試套件導出
│   ├── task_spec.yaml                          # 【Step 4 邊界宣告】商業展示任務規格與 50GB 熔斷門檻設定
│   ├── test_drone_closure.py                   # 【Step 3 四大門禁】純 ASCII 英文單元測試 (§3.4.24)
│   └── run_test_task.py                        # 【Step 4 黑盒驗收】雙場景端到端驗收腳本 (Scenario A/B)
│
└── 📂 assets/                                  # 【資產庫存抽屜】PBR 貼圖數據、展示成片與 WORM 審計收執庫
    ├── README_ASSETS.md                        # 無人機多媒體與貼圖素材庫清冊說明書
    ├── drone_pbr_config.json                   # 碳纖維粗糙度、旋翼離子藍發光參數與常數定義
    ├── sample_export.webm                      # 原生 60 FPS 無損宣傳樣片 (由 web_studio 導出)
    └── 📂 audit_receipts/                      # WORM 不可篡改導演審計收執保險庫
        ├── .gitkeep                            # Git 0 位元組佔位保全標籤
        └── WORM-DRONE-XXXXXXXXXXXX.json        # 物理清零 (0xAA->0x00) 與成片導出之收執憑證
```
