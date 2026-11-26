# -*- coding: utf-8 -*-
"""
PHANToM GRID :: Act 2 - Spec-First Architecture for PG-MOD-15-FORCE
Generates:
1. README.md (with Full Annotated File Tree)
2. docs/SPEC_15_Force_Tactile_Sandbox.md (Full 4-Diagrams & 1-Table)
3. docs/TABLE_01_DEFENSE_MATRIX.md (Independent Matrix)
4. diagrams/ (01~05 .mmd Independent Vector Files)
Decree: §3.4.40 Three-Act Sovereign Workflow
Standard: All judged strictly according to file structure and official / PHANToM Grid requirements!
"""
from pathlib import Path

MODULE_ROOT = Path(r"G:\我的雲端硬碟\260803_opencode\04_功能模組庫_Level2_Modules\force_tactile_sandbox")
DOCS_DIR = MODULE_ROOT / "docs"
DIAG_DIR = MODULE_ROOT / "diagrams"

BT = chr(96) * 3

ANNOTATED_FILE_TREE = (
    BT + "text\n"
    "G:\\我的雲端硬碟\\260803_opencode\\04_功能模組庫_Level2_Modules\\force_tactile_sandbox\\\n"
    "│\n"
    "├── 📜 README.md                                # 【首頁總綱】模組全景總綱 (FM-VLA 力觸覺記憶 ✕ 1.35x 剛性幾何阻尼 ✕ 檔案結構備註)\n"
    "├── ⚙️ pyproject.toml                           # 【環境配置】Python 專案構建標準 (Python >=3.10, PyTorch, Triton 依賴宣告)\n"
    "├── 📋 requirements.txt                         # 【依賴清單】生產環境核心相依套件 (torch, triton, pydantic, pyyaml, pytest)\n"
    "├── 🛠️ act1_make_mod15_drawers.py               # 【第一動】抽屜骨架定錨腳本 (§3.4.40)\n"
    "├── 🛠️ act2_write_mod15_specs.py                # 【第二動】四圖一表規格白皮書先行腳本 (§3.4.40)\n"
    "│\n"
    "├── 📂 docs/                                    # 【規格天卷抽屜】Step 1 頂層四圖一表規格說明天卷抽屜 (§3.4.38)\n"
    "│   ├── SPEC_15_Force_Tactile_Sandbox.md        # 滿血四圖一表白皮書 (含 FM-VLA 力矩流、拓撲圖、時序圖、狀態圖、熔斷圖與目錄映射)\n"
    "│   ├── ARCHITECTURE_WHITEPAPER.md             # 車規級微牛頓力觸覺反饋、接觸力學與剛性阻尼架構白皮書\n"
    "│   └── TABLE_01_DEFENSE_MATRIX.md             # 表一防禦矩陣 (85Nm 紅線/微牛頓解算/50GB 熔斷/ASIL-D 等級速查表)\n"
    "│\n"
    "├── 📂 diagrams/                                # 【好萊塢圖資抽屜】Mermaid 向量圖資原始碼抽屜 (好萊塢級高精渲染)\n"
    "│   ├── 01_system_topology.mmd                 # 圖一：FM-VLA 力觸覺記憶流向與總體拓撲圖原始碼 (graph TD)\n"
    "│   ├── 02_agent_sequence.mmd                  # 圖二：微秒級力矩解算與阻尼動態介入時序圖原始碼 (sequenceDiagram)\n"
    "│   ├── 03_fsm_state_machine.mmd               # 圖三：接觸剛度動態躍遷狀態機圖原始碼 (1.00x -> 1.35x stateDiagram-v2)\n"
    "│   ├── 04_security_boundary.mmd               # 圖四：力矩超載預警、VRAM 50GB 熔斷與安全邊界圖原始碼 (graph LR)\n"
    "│   └── 05_defense_matrix_table.mmd            # 表一：系統防禦矩陣圖資原始碼 (Markdown Table 向量)\n"
    "│\n"
    "├── 📂 src/                                     # 【代碼實體抽屜】Step 2 雙軌代碼雙核心生產實體抽屜\n"
    "│   ├── __init__.py                             # 公開介面導出 (導出 ForceTactileRunner 外殼狀態機)\n"
    "│   ├── runner.py                               # 軌道 A 外殼狀態機 (Phase 1~4 全生命週期守護、Nonce 巡檢、VRAM 監控與看門狗)\n"
    "│   │                                           #   ├── _phase1_ingress (力傳感 Ingress Nonce 驗證與 50GB 顯存硬前檢)\n"
    "│   │                                           #   ├── _phase2_staging (Pinned L1 SRAM 力矩緩存原位排程)\n"
    "│   │                                           #   ├── _phase3_compute (FM-VLA 富接觸預測與 1.35x 幾何阻尼動態仲裁)\n"
    "│   │                                           #   └── _phase4_governance (2-Pass ZDR 物理覆寫清零與 WORM 存證簽發)\n"
    "│   ├── kernels/                                # 底層硬體加速微內核抽屜 (Track B 硬體層)\n"
    "│   │   ├── __init__.py                         # 算子公開導出\n"
    "│   │   └── force_triton_kernel.py              # 軌道 B 核心 1：Triton 微秒級法向力/剪切力解算器 (L1 SRAM 原位計算 <= 1.85us)\n"
    "│   └── engine/                                 # 具身力觸覺記憶引擎抽屜 (Track B 算法層)\n"
    "│       ├── __init__.py                         # 引擎公開導出\n"
    "│       └── fm_vla_memory_engine.py             # 軌道 B 核心 2：FM-VLA 富接觸力矩歷史回放、時序特徵評估與能量預測引擎\n"
    "│\n"
    "├── 📂 tests/                                   # 【雙驗收抽屜】Step 3 原子閉環四大門禁與 Step 4 黑盒任務驗收套件\n"
    "│   ├── __init__.py                             # 測試套件導出\n"
    "│   ├── task_spec.yaml                          # 【Step 4 邊界宣告】黑盒任務規格、85Nm 抱閘門檻與混沌注入參數配置\n"
    "│   ├── test_force_closure.py                   # 【Step 3 四大門禁】純 ASCII 英文單元測試 (§3.4.24)：\n"
    "│   │                                           #   ├── [TEST 1] Nominal Force Latency Check (<= 1.85us SRAM 延遲)\n"
    "│   │                                           #   ├── [TEST 2] 50GB Global VRAM Meltdown Trip (硬熔斷阻斷)\n"
    "│   │                                           #   ├── [TEST 3] Force Overload (>85Nm) 1.35x Damping Jump (剛性阻尼躍遷)\n"
    "│   │                                           #   └── [TEST 4] 2-Pass ZDR Memory Purge & WORM Receipt (物理覆寫銷毀)\n"
    "│   └── run_test_task.py                        # 【Step 4 黑盒驗收】雙場景端到端驗收腳本：\n"
    "│                                               #   ├── Scenario A: 黃金基準名義微牛頓抓取裝配壓測 (50 Runs 連續穩定)\n"
    "│                                               #   └── Scenario B: 極限混沌故障注入壓測 (力矩超載/關節撕裂/顯存熔斷)\n"
    "│\n"
    "└── 📂 assets/                                  # 【資產庫存抽屜】力觸覺幾何配置、測試數據庫與 WORM 審計收執庫\n"
    "    ├── README_ASSETS.md                        # 力觸覺素材庫清冊說明書\n"
    "    ├── force_sensor_calib.json                 # 六維力傳感器剛度矩陣、接觸閾值與靜態標定參數\n"
    "    ├── nominal_tactile_sample.json             # 60Hz 名義柔順裝配六維力矩基準時序樣本 (Baseline)\n"
    "    ├── overload_collision_sample.json          # 極限碰撞剪切力過載故障注入樣本 (>85Nm 觸發源)\n"
    "    └── 📂 audit_receipts/                      # WORM 不可篡改力控審計收執保險庫\n"
    "        ├── .gitkeep                            # Git 0 位元組佔位保全標籤\n"
    "        └── WORM-FORCE-XXXXXXXXXXXX.json        # 物理清零 (0xAA->0x00) 與力矩阻尼通過之收執憑證\n"
    + BT
)

# 1. 寫入 README.md
readme_text = (
    "# PG-MOD-15-FORCE :: Force-based Tactile Damping Sandbox\n"
    "> **核心規格** : FM-VLA Force-Memory Engine ✕ Single-Microsecond SRAM Force Kernel  \n"
    "> **最高統帥** : 🎖️ 霸丸總指揮官 Jack Hu (Solo Architect)  \n"
    "> **安全等級** : ASIL-D Functional Safety Guaranteed (85Nm E-STOP / 1.35x Damping)  \n\n"
    "---\n\n"
    "## 📂 專案檔案結構 (Project File Tree / Repository Topology)\n"
    "以下為本模組之全域抽屜結構樹，已包含各模組部件之具體職責、算子特性與安全邊界備註：\n\n"
    + ANNOTATED_FILE_TREE + "\n\n"
    "---\n\n"
    "## 🏛️ 核心架構白皮書 (Whitepaper)\n"
    "完整技術規格與四圖一表請參閱 [docs/SPEC_15_Force_Tactile_Sandbox.md](docs/SPEC_15_Force_Tactile_Sandbox.md)。\n"
)
(MODULE_ROOT / "README.md").write_text(readme_text, encoding="utf-8")

# 2. 獨立 5 大 Mermaid 向量圖資內容
diag_01 = """graph TD
    subgraph IngressLayer ["Phase 1: Force Telemetry Ingress"]
        SENSOR["6-Axis Force/Torque Sensor Ingress"] --> NONCE["Nonce & VRAM Pre-check Guard"]
        NONCE --> SRAM_STAGING["Pinned Host-to-Device SRAM Staging"]
    end
    subgraph SRAM_Microkernel ["Level 1: 1.85us Force Triton Kernel"]
        SRAM_STAGING --> TRITON_FORCE["Triton Fused Force/Torque Microkernel"]
        TRITON_FORCE --> BANK_GUARD["Zero Bank Conflict Guard (<1.85us)"]
    end
    subgraph FMVLA_Engine ["Level 2: FM-VLA Force Memory Nexus"]
        BANK_GUARD --> FM_ENC["Contact-Rich Force Memory Sequence Encoder"]
        FM_ENC --> PREDICTOR["Future Contact Force Predictor"]
        PREDICTOR --> STIFFNESS["Active Compliance & Stiffness Arbiter"]
    end
    subgraph DampingGovernor ["Phase 3: 1.35x Kinematic Damping Governor"]
        STIFFNESS --> FORCE_CHK{"Contact Torque > 85Nm or High Jitter?"}
        FORCE_CHK -- "Nominal (<=45Nm)" --> DAMP_NOM["Nominal Damping 1.00x"]
        FORCE_CHK -- "Violation (>85Nm)" --> DAMP_ACT["Active Damping Jump 1.35x"]
        DAMP_NOM --> ACTUATION["Robot Actuation Stream"]
        DAMP_ACT --> ACTUATION
    end
    subgraph PhysicalSafety ["Phase 4: ASIL-D Meltdown & ZDR Vault"]
        ACTUATION --> VRAM_MONITOR{"VRAM >= 50GB?"}
        VRAM_MONITOR -- "Yes" --> HARD_ESTOP["ASIL-D Hardware E-STOP & Power Brake"]
        VRAM_MONITOR -- "No" --> PURGE["2-Pass ZDR Bitwise Purge (0xAA -> 0x00)"]
        PURGE --> WORM_VAULT["WORM Audit Receipt Engine (PG-RECEIPT-FORCE)"]
    end"""

diag_02 = """sequenceDiagram
    autonumber
    actor Commander as Supreme Commander / Robot Hardware
    participant Sentinel as Ingress Sentinel (Phase 1)
    participant SRAM as Triton Force Microkernel
    participant Engine as FM-VLA Memory Engine
    participant Governor as 1.35x Damping Governor (Phase 3)
    participant Vault as 2-Pass ZDR & WORM Vault (Phase 4)

    Commander->>Sentinel: Dispatch 6-Axis Force Telemetry Frame
    Sentinel->>Sentinel: Assert Ingress Nonce & VRAM (<50GB)
    Sentinel->>SRAM: Zero-Copy Load into L1 Shared SRAM Memory
    SRAM->>SRAM: Run Fused Force Solver (Latency <= 1.85us)
    SRAM->>Engine: Forward Pure Force-Torque Tensor
    Engine->>Engine: Contact Force Rollout & Stiffness Evaluation
    Engine->>Governor: Emit Contact Torque & Impact Energy
    alt Contact Torque > 85Nm or High Jitter
        Governor->>Governor: Force Dynamic 1.35x Rigid Damping Jump
    else Nominal Compliant Trajectory
        Governor->>Governor: Maintain Nominal 1.00x Damping
    end
    Governor->>Commander: Stream Real-World Actuation Signal
    Commander->>Vault: Batch Closure & Execution Complete
    Vault->>Vault: 2-Pass Bitwise Overwrite (0xAA -> 0x00)
    Vault-->>Commander: Sign Monotonic Receipt (WORM-FORCE-PASS)"""

diag_03 = """stateDiagram-v2
    [*] --> STATE_IDLE: System Boots & Force Sensor Pre-check
    STATE_IDLE --> STATE_SRAM_KERNEL: Ingress Frame Verified (VRAM < 50GB)
    STATE_SRAM_KERNEL --> STATE_FMVLA_COMPUTE: SRAM Latency <= 1.85us Verified
    STATE_FMVLA_COMPUTE --> STATE_DAMPED_THROTTLE: Impact / Torque Spike (>85Nm) (Damping = 1.35x)
    STATE_DAMPED_THROTTLE --> STATE_FMVLA_COMPUTE: Contact Torque Nominal (<=45Nm)
    STATE_FMVLA_COMPUTE --> STATE_HARD_ESTOP: VRAM >= 50.0GB or Rupture
    STATE_FMVLA_COMPUTE --> STATE_ZDR_PURGE: Assembly Succeeded (Zero Overload)
    STATE_HARD_ESTOP --> STATE_ZDR_PURGE: Emergency Brake & Zeroize
    STATE_ZDR_PURGE --> [*]: Bitwise Clean (0x00) & WORM Sealed"""

diag_04 = """graph LR
    subgraph Zone0_Nominal ["Zone 0: Nominal Zone"]
        N1["VRAM: 0.0 - 45.0 GB"]
        N2["SRAM Latency: <= 1.85 us"]
        N3["Contact Torque: <= 45.0 Nm"]
        N4["Kinematic Damping: 1.00x"]
    end
    subgraph Zone1_Throttle ["Zone 1: Throttle Zone"]
        T1["VRAM: 45.0 - 50.0 GB"]
        T2["Contact Torque: 45.0 - 85.0 Nm"]
        T3["Damping Jump: 1.35x Active"]
    end
    subgraph Zone2_Meltdown ["Zone 2: ASIL-D Meltdown"]
        M1["VRAM: >= 50.0 GB (Hard E-STOP)"]
        M2["Contact Torque: > 85.0 Nm"]
        M3["FTTI Lock: <= 50.0 ms"]
        M4["2-Pass ZDR Purge"]
    end
    Zone0_Nominal --> Zone1_Throttle
    Zone1_Throttle --> Zone2_Meltdown"""

table_01_text = """# 表一：系統資源調配、臨界邊界與防禦矩陣表 (Defense Matrix :: PG-MOD-15-FORCE)

| 關鍵安全指標 (Key Metric) | 標稱標準 (Nominal) | 警報臨界點 (Warning) | 硬熔斷紅線 (Hard E-STOP) | 防禦阻尼 / 熔斷機制 (Defense SOP) | ASIL 等級 |
| :--- | :---: | :---: | :---: | :--- | :---: |
| **SRAM 力矩解算延遲** | <= 1.85 us | 3.50 us | > 10.0 us | 換頁阻斷，強制回退靜態快取分配 | ASIL-D |
| **全域顯存佔用 (VRAM)** | <= 28.0 GB | 45.0 GB | >= 50.0 GB | 立即觸發 HARD_MELTDOWN 抱閘鎖死 | ASIL-D |
| **接觸法向/剪切力矩** | <= 45.0 Nm | 70.0 Nm | > 85.0 Nm | 切換 1.35x 剛性幾何阻尼 / ASIL-D 抱閘斷電 | ASIL-D |
| **微牛頓高靈敏度反饋** | 0.01 N | 0.05 N | > 0.20 N | 自動調整柔順剛度矩陣，防夾碎物體 | ASIL-B |
| **端到端控制循環幀率** | 60 FPS (16.66 ms) | 45 FPS (22.2 ms) | < 30 FPS | 降級模式，自動啟動 1.35x 平滑補償 | ASIL-B |
| **記憶體殘留清理 (ZDR)** | 0.000000 MB | > 0.0001 MB | 任何弱引用未置零 | 2-Pass (0xAA -> 0x00) 雙重物理覆寫 | ASIL-D |
| **WORM 存證防重放 (Nonce)** | 嚴格單調遞增 | 重複 Nonce 請求 | 雜湊值碰撞衝突 | 重放攻擊即刻攔截拋出 SecurityError | ASIL-D |
"""

# 3. 獨立落盤 diagrams/01~05.mmd
(DIAG_DIR / "01_system_topology.mmd").write_text(diag_01, encoding="utf-8")
(DIAG_DIR / "02_agent_sequence.mmd").write_text(diag_02, encoding="utf-8")
(DIAG_DIR / "03_fsm_state_machine.mmd").write_text(diag_03, encoding="utf-8")
(DIAG_DIR / "04_security_boundary.mmd").write_text(diag_04, encoding="utf-8")
(DIAG_DIR / "05_defense_matrix_table.mmd").write_text(table_01_text, encoding="utf-8")

# 4. 寫入 docs/TABLE_01_DEFENSE_MATRIX.md
(DOCS_DIR / "TABLE_01_DEFENSE_MATRIX.md").write_text(table_01_text, encoding="utf-8")

# 5. 寫入 docs/SPEC_15_Force_Tactile_Sandbox.md
spec_15_text = (
    "# SPEC_15 :: Force-based Tactile Damping Sandbox Specification\n"
    "Full Spec-First Architecture Whitepaper (§3.4.38 & §3.4.40 Sovereign Constitution)\n\n"
    "---\n\n"
    "## 1. System Overall Topology Diagram (圖一：系統總體架構與拓撲圖)\n"
    + BT + "mermaid\n" + diag_01 + "\n" + BT + "\n\n"
    "---\n\n"
    "## 2. Full Lifecycle Sequence Diagram (圖二：全生命週期時序圖)\n"
    + BT + "mermaid\n" + diag_02 + "\n" + BT + "\n\n"
    "---\n\n"
    "## 3. Dynamic Values & Damping State Diagram (圖三：動態數值與阻尼狀態圖)\n"
    + BT + "mermaid\n" + diag_03 + "\n" + BT + "\n\n"
    "---\n\n"
    "## 4. Security Boundary & Meltdown Diagram (圖四：安全邊界與顯存熔斷圖)\n"
    + BT + "mermaid\n" + diag_04 + "\n" + BT + "\n\n"
    "---\n\n"
    "## 5. System Boundary & Defense Matrix (表一：系統防禦矩陣表)\n"
    + table_01_text + "\n\n"
    "---\n\n"
    "## 附錄：模組目錄拓撲與檔案指針清冊 (Directory Mapping)\n"
    + ANNOTATED_FILE_TREE + "\n"
)
(DOCS_DIR / "SPEC_15_Force_Tactile_Sandbox.md").write_text(spec_15_text, encoding="utf-8")

print(f"[SUCCESS] Act 2 Completed for PG-MOD-15-FORCE!")
print(f"  - README.md: Written with Annotated File Tree!")
print(f"  - docs/SPEC_15_Force_Tactile_Sandbox.md: Written with Full 4-Diagrams & 1-Table!")
print(f"  - docs/TABLE_01_DEFENSE_MATRIX.md: Written!")
print(f"  - diagrams/: 5 Independent .mmd Files Written!")
print("\n[✔] ACT 2 SEALED: SPECIFICATIONS & VISUAL ASSETS 100% READY FOR ACT 3 CODE!")