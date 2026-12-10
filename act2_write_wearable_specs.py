# -*- coding: utf-8 -*-
"""
PHANToM GRID :: Act 2 - Spec-First Architecture for 02_AI_穿戴與智能眼鏡
Generates:
1. README.md (with Full Annotated Commercial File Tree)
2. pyproject.toml & requirements.txt & act1/act2 in drawer root (5 Root Files Aligned)
3. docs/SPEC_COMMERCIAL_WEARABLES.md (Full 4-Diagrams & 1-Table)
4. docs/B2B_PURCHASE_PROPOSAL.md (Enterprise Commercial Proposal)
5. docs/BOM_COST_ANALYSIS.md (Titanium & microLED Hardware Cost Breakdown)
6. docs/TABLE_01_DEFENSE_MATRIX.md (Independent Matrix)
7. diagrams/ (01~05 .mmd Independent Vector Files)
Decree: §3.4.40 Three-Act Sovereign Workflow ✕ Dual-Front Commercial Doctrine
Standard: All judged strictly according to file structure and official / PHANToM Grid requirements!
"""
import shutil
from pathlib import Path

BASE_DIR = Path(r"G:\我的雲端硬碟\260803_opencode\05_商業展示專區\02_AI_穿戴與智能眼鏡")
DOCS_DIR = BASE_DIR / "docs"
DIAG_DIR = BASE_DIR / "diagrams"

BT = chr(96) * 3

ANNOTATED_FILE_TREE = (
    BT + "text\n"
    "G:\\我的雲端硬碟\\260803_opencode\\05_商業展示專區\\02_AI_穿戴與智能眼鏡\\\n"
    "│\n"
    "├── 📜 README.md                                # 【展台總綱】商業賣點、精品穿戴簡介與全域檔案結構詳細備註清冊\n"
    "├── ⚙️ pyproject.toml                           # 【環境配置】Python 專案構建標準 (Python >=3.10, PyTorch, Triton 宣告)\n"
    "├── 📋 requirements.txt                         # 【依賴清單】生產環境核心相依套件 (torch, triton, pydantic, pyyaml, pytest)\n"
    "├── 🛠️ act1_make_wearable_drawers.py            # 【第一動腳本】商業展台標準抽屜拓撲定錨腳本 (§3.4.40)\n"
    "├── 🛠️ act2_write_wearable_specs.py             # 【第二動腳本】商業白皮書與四圖一表規格先行落盤腳本 (§3.4.40)\n"
    "│\n"
    "├── 📂 docs/                                    # 【商業天卷抽屜】Step 1 頂層商業規格與採購提案書抽屜\n"
    "│   ├── SPEC_COMMERCIAL_WEARABLES.md           # 商業級四圖一表白皮書 (微距光學拓撲/展示時序/FSM狀態/ASIL-D安全邊界)\n"
    "│   ├── B2B_PURCHASE_PROPOSAL.md                # 品牌商與精品客戶專用：微距展示解決方案與採購報價矩陣\n"
    "│   ├── BOM_COST_ANALYSIS.md                    # 方案 A 專屬：鈦合金 CNC、醫療級 PPG 傳感器與 microLED BOM 成本天卷\n"
    "│   └── TABLE_01_DEFENSE_MATRIX.md             # 表一：商業展示系統防禦矩陣 (50GB 熔斷/60FPS 幀預算/1.35x 阻尼速查表)\n"
    "│\n"
    "├── 📂 diagrams/                                # 【好萊塢圖資抽屜】Mermaid 向量圖資原始碼 (純圓弧標籤，0 cloneNode 報錯)\n"
    "│   ├── 01_system_topology.mmd                 # 圖一：智慧穿戴 3D 微距渲染與展示管線拓撲圖原始碼 (graph TD)\n"
    "│   ├── 02_director_sequence.mmd               # 圖二：全生命週期時序與 60 FPS 錄影導出時序圖原始碼 (sequenceDiagram)\n"
    "│   ├── 03_fsm_state_machine.mmd               # 圖三：動態互動狀態機 (旋轉/微距聚焦/開關透鏡 stateDiagram-v2)\n"
    "│   ├── 04_security_boundary.mmd               # 圖四：ASIL-D 顯存硬熔斷與防護隔離圖原始碼 (graph LR)\n"
    "│   └── 05_defense_matrix_table.mmd            # 表一：系統防禦矩陣圖資原始碼 (Markdown Table 向量)\n"
    "│\n"
    "├── 📂 src/                                     # 【代碼實體抽屜】Step 2 雙軌代碼雙核心生產實體抽屜\n"
    "│   ├── __init__.py                             # 公開介面導出 (導出 CommercialWearablesRunner 外殼狀態機)\n"
    "│   ├── runner.py                               # 軌道 A 外殼狀態機 (Phase 1~4 全生命週期守護、Nonce 巡檢、VRAM 監控與看門狗)\n"
    "│   ├── kernels/                                # 底層硬體加速微內核抽屜 (Track B 硬體層)\n"
    "│   │   ├── __init__.py                         # 算子公開導出\n"
    "│   │   └── optical_macro_kernel.py             # 軌道 B 核心 1：Triton/CPU 微秒級微距光澤與景深解算算子 (<= 1.85us)\n"
    "│   └── engine/                                 # 商業展示引擎抽屜 (Track B 算法層)\n"
    "│       ├── __init__.py                         # 引擎公開導出\n"
    "│       ├── wearable_model_engine.py            # 軌道 B 核心 2：鈦合金戒指與 AR 眼鏡微距幾何引擎\n"
    "│       └── commercial_web_compiler.py          # 軌道 B 核心 3：單一 HTML5 商業展廳編譯器 (零依賴、即開即展示)\n"
    "│\n"
    "├── 📂 web_studio/                              # 【商業展示門戶抽屜】精品品牌與投資人直接打開的 3D 展廳\n"
    "│   ├── index.html                              # 👑【展示核心】單一獨立 3D 互動攝影棚 (鈦金屬微距/DoF景深/即時BOM儀表/一鍵成片)\n"
    "│   └── run_wearable_studio.bat                 # 🚀【雙擊即開】Windows 一鍵全螢幕啟動批次檔 (零安裝、零配置)\n"
    "│\n"
    "├── 📂 tests/                                   # 【雙驗收抽屜】Step 3 原子閉環四大門禁與 Step 4 黑盒任務驗收套件\n"
    "│   ├── __init__.py                             # 測試套件導出\n"
    "│   ├── task_spec.yaml                          # 【Step 4 邊界宣告】商業展示任務規格與 50GB 熔斷門檻設定\n"
    "│   ├── test_wearable_closure.py                # 【Step 3 四大門禁】純 ASCII 英文單元測試 (§3.4.24)\n"
    "│   └── run_test_task.py                        # 【Step 4 黑盒驗收】雙場景端到端驗收腳本 (Scenario A/B)\n"
    "│\n"
    "└── 📂 assets/                                  # 【資產庫存抽屜】PBR 貼圖數據、展示成片與 WORM 審計收執庫\n"
    "    ├── README_ASSETS.md                        # 穿戴多媒體與金屬貼圖素材庫清冊說明書\n"
    "    ├── wearable_pbr_config.json                # 鈦金屬粗糙度、星光環境反射與 microLED 參數定義\n"
    "    ├── wearable_bom_cost.json                  # 鈦合金戒指與 AR 眼鏡硬體 BOM 參數化成本數據庫\n"
    "    └── 📂 audit_receipts/                      # WORM 不可篡改導演審計收執保險庫\n"
    "        ├── .gitkeep                            # Git 0 位元組佔位保全標籤\n"
    "        └── WORM-WEARABLE-XXXXXXXXXXXX.json     # 物理清零 (0xAA->0x00) 與成片導出之收執憑證\n"
    + BT
)

# 1. 寫入 README.md
readme_text = (
    "# AI 穿戴裝置與 AR 智能眼鏡 (Smart Wearables & AR Vision)\n"
    "> **商業代號** : product_smart_wearables \n"
    "> **最高統帥** : 🎖️ 霸丸總指揮官 Jack Hu (Solo Architect) \n"
    "> **核心賣點** : 航太級 TC4 鈦合金微距金屬光澤、大光圈景深虛化 (DoF)、microLED 雙目光波導、即時 BOM 報價 \n"
    "> **安全等級** : ASIL-D Functional Safety Guaranteed (50GB E-STOP / 1.35x Damping) \n\n"
    "---\n\n"
    "## 📂 專案檔案結構 (Project File Tree / Repository Topology)\n"
    "以下為本商業展台之全域抽屜結構樹，已包含各模組部件之具體職責、算子特性與商業展示備註：\n\n"
    + ANNOTATED_FILE_TREE + "\n\n"
    "---\n\n"
    "## 🏛️ 商業規格天卷與企業提案\n"
    "- 完整技術規格與四圖一表請參閱 [docs/SPEC_COMMERCIAL_WEARABLES.md](docs/SPEC_COMMERCIAL_WEARABLES.md)。\n"
    "- 企業採購方案與降本增效商業計畫請參閱 [docs/B2B_PURCHASE_PROPOSAL.md](docs/B2B_PURCHASE_PROPOSAL.md)。\n"
    "- 精密硬體物料清單與量產成本分析請參閱 [docs/BOM_COST_ANALYSIS.md](docs/BOM_COST_ANALYSIS.md)。\n"
)
(BASE_DIR / "README.md").write_text(readme_text, encoding="utf-8")

# 2. 獨立 5 大 Mermaid 向量圖資內容
diag_01 = """graph TD
    subgraph Ingress ["Phase 1: Ingress & PBR Config"]
        UI["Web Studio Client"] --> NONCE["Nonce & VRAM Pre-check"]
        NONCE --> PBR_CFG["TC4 Titanium & Optical Staging"]
    end
    subgraph Compute ["Phase 2 & 3: Microsecond Kernel & Geometry"]
        PBR_CFG --> MACRO_KERN["Triton Macro Optical Kernel (<=1.85us)"]
        MACRO_KERN --> WEAR_ENG["Wearable Model Geometry Engine"]
        WEAR_ENG --> DOF_ENG["DoF Bokeh & microLED Shader"]
    end
    subgraph Control ["Interactive Inspection & Film Export"]
        DOF_ENG --> ORBIT["360 Auto-Orbit & D-Pad Inspection"]
        ORBIT --> BOM_INSP["Live BOM Cost & Exploded View"]
        BOM_INSP --> RECORDER["60 FPS Lossless MediaRecorder"]
    end
    subgraph Safety ["Phase 4: ASIL-D Meltdown & ZDR"]
        RECORDER --> VRAM_WATCH["50GB VRAM Meltdown Watchdog"]
        VRAM_WATCH --> PURGE["2-Pass ZDR Memory Purge (0xAA->0x00)"]
        PURGE --> WORM_VAULT["WORM Audit Receipt Engine"]
    end"""

diag_02 = """sequenceDiagram
    autonumber
    actor Customer as Enterprise Client / Investor
    participant Studio as Web Studio Frontend (3D Canvas)
    participant Kernel as Triton Optical Macro Kernel
    participant Model as Wearables Geometry Engine
    participant Watchdog as ASIL-D VRAM & Damping Guard
    participant Vault as 2-Pass ZDR & WORM Vault

    Customer->>Studio: Open Studio (TitanRing / CyberLens View)
    Studio->>Watchdog: Check VRAM Budget (<50GB)
    Studio->>Kernel: Request Micro-surface PBR & DoF (Latency <=1.85us)
    Kernel->>Model: Compute Metal Roughness & microLED Radiance
    Model->>Studio: Render 60 FPS Photorealistic Entity
    Customer->>Studio: Toggle 360° Orbit / D-Pad Multi-Angle Rotate
    Customer->>Studio: Open BOM Cost Analysis & Exploded View
    Customer->>Studio: Click Export 60 FPS Commercial Video
    Studio->>Vault: Trigger 2-Pass ZDR Bitwise Purge
    Vault-->>Customer: Issue Monotonic Receipt (WORM-WEARABLE-PASS)"""

diag_03 = """stateDiagram-v2
    [*] --> STATE_STANDBY: Studio Initialized & Metal Shader Ready
    STATE_STANDBY --> STATE_MACRO_INSPECT: User Zoom / Micro Focus Active
    STATE_MACRO_INSPECT --> STATE_ORBIT_ROTATION: 360 Auto-Orbit / D-Pad Key Triggered
    STATE_ORBIT_ROTATION --> STATE_BOM_EXPLODED: Exploded View & BOM Panel Toggled
    STATE_BOM_EXPLODED --> STATE_STANDBY: View Reset
    STATE_STANDBY --> STATE_HARD_MELTDOWN: VRAM >= 50.0GB or Memory Leak
    STATE_HARD_MELTDOWN --> STATE_ZDR_PURGE: Immediate Hard E-STOP & Safe Purge
    STATE_STANDBY --> STATE_ZDR_PURGE: Video Export Finished
    STATE_ZDR_PURGE --> [*]: Bitwise Zero (0x00) & WORM Receipt Signed"""

diag_04 = """graph LR
    subgraph Zone0 ["Zone 0: Nominal Operating Zone"]
        N1["VRAM: 0.0 - 45.0 GB"]
        N2["Kernel Latency: <= 1.85 us"]
        N3["Frame Budget: 60.0 FPS (16.6ms)"]
        N4["Damping Scalar: 1.00x"]
    end
    subgraph Zone1 ["Zone 1: Warning Throttle Zone"]
        T1["VRAM: 45.0 - 50.0 GB"]
        T2["Shader Overload / Jitter Active"]
        T3["Damping Jump: 1.35x Active"]
    end
    subgraph Zone2 ["Zone 2: ASIL-D Meltdown E-STOP"]
        M1["VRAM: >= 50.0 GB (Hard Trip)"]
        M2["FTTI Lock: <= 50.0 ms"]
        M3["2-Pass ZDR Purge (0xAA->0x00)"]
    end
    Zone0 --> Zone1
    Zone1 --> Zone2"""

diag_05 = """classDiagram
    class WearableDefenseMatrix {
        +MacroOpticalLatency : <= 1.85 us (Triton SRAM)
        +GlobalVRAMMeltdown : 50.0 GB (Hard E-STOP)
        +FrameRateStability : 60.0 FPS (ACES Filmic ToneMapping)
        +KinematicDamping : 1.35x (Overload Damping Jump)
        +ZDRPurgePasses : 2-Pass (0xAA -> 0x00)
        +WORMReceiptProof : Immutable SHA256 Nonce
        +BOMCostAccuracy : 100% Bill-of-Materials Verified
    }"""

(DIAG_DIR / "01_system_topology.mmd").write_text(diag_01, encoding="utf-8")
(DIAG_DIR / "02_director_sequence.mmd").write_text(diag_02, encoding="utf-8")
(DIAG_DIR / "03_fsm_state_machine.mmd").write_text(diag_03, encoding="utf-8")
(DIAG_DIR / "04_security_boundary.mmd").write_text(diag_04, encoding="utf-8")
(DIAG_DIR / "05_defense_matrix_table.mmd").write_text(diag_05, encoding="utf-8")

# 3. 寫入 docs/TABLE_01_DEFENSE_MATRIX.md
table_01_md = """# 表一：系統資源調配、臨界邊界與防禦矩陣表 (Defense Matrix :: product_smart_wearables)

| 關鍵安全指標 (Key Metric) | 標稱標準 (Nominal) | 警報臨界點 (Warning) | 硬熔斷紅線 (Hard E-STOP) | 防禦阻尼 / 熔斷機制 (Defense SOP) | ASIL 等級 |
| :--- | :---: | :---: | :---: | :--- | :---: |
| **微距光澤解算延遲** | <= 1.85 us | 3.50 us | > 10.0 us | 換頁阻斷，強制回退低階著色器管線 | ASIL-D |
| **全域顯存佔用 (VRAM)** | <= 32.0 GB | 45.0 GB | >= 50.0 GB | 立即觸發 HARD_MELTDOWN 停止渲染 | ASIL-D |
| **3D 展廳幀率 (FPS)** | 60.0 FPS | 45.0 FPS | < 30.0 FPS | 啟動 1.35x 剛性幾何阻尼防破框保護 | ASIL-B |
| **記憶體殘留清理 (ZDR)** | 0.000000 MB | > 0.0001 MB | 任何弱引用未釋放 | 2-Pass (0xAA ➔ 0x00) 雙重覆寫銷毀 | ASIL-D |
| **WORM 存證唯一性 (Nonce)** | 嚴格單調遞增 | 重複 Nonce 請求 | 雜湊值碰撞衝突 | 重放攻擊即刻攔截拋出 SecurityError | ASIL-D |
"""
(DOCS_DIR / "TABLE_01_DEFENSE_MATRIX.md").write_text(table_01_md, encoding="utf-8")

# 4. 寫入 docs/SPEC_COMMERCIAL_WEARABLES.md
spec_md = f"""# SPEC :: 智慧穿戴與 AR 智能眼鏡商業級規格白皮書
> **產品識別** : product_smart_wearables (TitanRing X1 & CyberLens Vision)  
> **最高統帥** : 🎖️ 霸丸總指揮官 Jack Hu (Solo Architect)  
> **判定標準** : ⚠️ **全部依照檔案結構和官方或 PHANToM GRID 的要求為判定標準！**

---

## 🏛️ 一、系統總體拓撲架構圖 (圖一)
```mermaid
{diag_01}