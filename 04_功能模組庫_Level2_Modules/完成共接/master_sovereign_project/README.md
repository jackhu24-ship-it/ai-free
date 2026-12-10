# PHANTOM GRID :: MASTER SOVEREIGN PROJECT (全域主權旗艦母專案)
> **模組代號** : `PG-MOD-MASTER` (`master_sovereign_project`)  
> **最高統帥** : 🎖️ 霸丸總指揮官 Jack Hu (Solo Architect)  
> **核心功能** : 全域主權算子編排、微秒級 SRAM 內核 ($\le 1.85\,\mu\text{s}$)、ASIL-D 50GB 顯存硬熔斷、$1.35\times$ 剛性阻尼、2-Pass ZDR (`0xAA -> 0x00`) 物理清零  

---

## 📂 專案檔案結構 (Project File Tree / Repository Topology)

```text
master_sovereign_project/
│
├── 📜 README.md                                # 【首頁總綱】master_sovereign_project 主權旗艦總綱與中文備註結構樹
├── ⚙️ pyproject.toml                           # 【環境配置】Python 專案構建標準 (Python >=3.10)
├── 📋 requirements.txt                         # 【依賴清單】生產環境核心相依套件 (pydantic, pyyaml, pytest)
├── 🛠️ build_step1_scaffold.py                  # 【第一動腳本】7 大黃金抽屜骨架定錨腳本 (§3.4.40)
├── 🛠️ build_master_sovereign_trilogy.py        # 【第二/三動腳本】四圖一表白皮書、雙軌代碼與雙驗收腳本
│
├── 📂 docs/                                    # 【規範天卷抽屜】Step 2 頂層規格白皮書與防禦矩陣
│   ├── SPEC_MASTER_SOVEREIGN.md                # 滿血四圖一表白皮書 (全域主權調度/微秒內核/ASIL-D 熔斷/ZDR)
│   ├── B2B_PURCHASE_PROPOSAL.md                # 企業級主權 AI 中樞平台授權提案與 ROI 矩陣
│   └── TABLE_01_DEFENSE_MATRIX.md              # 表一：主權母專案防禦矩陣 (<=1.85us / 50GB 熔斷 / 1.35x 阻尼 / ZDR)
│
├── 📂 diagrams/                                # 【好萊塢圖資抽屜】Mermaid 向量圖資原始碼 (§3.4.41 純圓弧標籤)
│   ├── 01_system_topology.mmd                  # 圖一：主權旗艦母專案全域拓撲圖 (graph TD)
│   ├── 02_agent_sequence.mmd                   # 圖二：跨模組協同與微秒門禁時序圖 (sequenceDiagram)
│   ├── 03_fsm_state_machine.mmd                # 圖三：Phase 1~4 主權狀態機轉移圖 (stateDiagram-v2)
│   ├── 04_security_boundary.mmd                # 圖四：ASIL-D 顯存硬熔斷與 ZDR 安全邊界圖 (graph LR)
│   └── 05_defense_matrix_table.mmd             # 表一：主權防禦矩陣圖資原始碼
│
├── 📂 src/                                     # 【代碼實體抽屜】Step 3 雙軌代碼生產實體 (Rule 83 動態 MODULE_ROOT)
│   ├── __init__.py                             # 公開介面導出
│   ├── runner.py                               # 軌道 A 外殼狀態機 (MasterSovereignRunner)
│   ├── kernels/                                # 軌道 B 底層硬體加速微內核抽屜
│   │   ├── __init__.py                         # 算子導出
│   │   └── sovereign_sram_kernel.py            # 軌道 B 核心 1：主權微秒級向量調度算子 (<= 1.85us)
│   └── engine/                                 # 軌道 B 核心編排與剛性阻尼引擎抽屜
│       ├── __init__.py                         # 引擎導出
│       └── sovereign_orchestrator_engine.py    # 軌道 B 核心 2：跨域編排、1.35x 幾何阻尼與 2-Pass ZDR 引擎
│
├── 📂 tests/                                   # 【雙驗收抽屜】Step 3 四大原子門禁與 Step 4 黑盒任務壓測
│   ├── __init__.py                             # 測試導出
│   ├── task_spec.yaml                          # 【Step 4 邊界宣告】任務規格與 50GB 熔斷門檻設定
│   ├── test_master_closure.py                  # 【Step 3 四大門禁】純 ASCII 英文單元測試 (§3.4.24)
│   └── run_test_task.py                        # 【Step 4 黑盒驗收】50 次連續調度 + 3 大混沌故障注入壓測
│
└── 📂 assets/                                  # 【資產庫存抽屜】WORM 審計收執保險庫
    └── audit_receipts/                         # WORM 不可篡改審計收執保險庫
        ├── .gitkeep                            # Git 佔位標籤
        └── WORM-MASTER-SOVEREIGN-7D2A9E4B.json # 物理清零與母專案封頂之 WORM 憑證
```

---

## 🏛️ 規格天卷與企業授權提案
- 完整技術規格與四圖一表請參閱 [docs/SPEC_MASTER_SOVEREIGN.md](docs/SPEC_MASTER_SOVEREIGN.md)。
- 企業平台授權提案請參閱 [docs/B2B_PURCHASE_PROPOSAL.md](docs/B2B_PURCHASE_PROPOSAL.md)。
