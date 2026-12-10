# 物理世界具身智慧與世界模型推演模組 (Embodied World Model Nexus)
> **模組代號** : PG-MOD-23-EMBODIED-WORLD  
> **最高統帥** : 🎖️ 霸丸總指揮官 Jack Hu (Solo Architect)  
> **核心功能** : 1024 維隱空間流形預判、跨構型物理自對弈沙盒、物理幻覺漂移檢測、ASIL-D 顯存硬熔斷  
> **安全等級** : ASIL-D Functional Safety Guaranteed (50GB VRAM E-STOP / 1.35x Damping)  

---

## 📂 專案檔案結構 (Project File Tree / Repository Topology)
以下為本具身模組之全域抽屜結構樹，已包含各模組部件之具體職責、算子特性與世界模型治理備註：

```text
G:\我的雲端硬碟\260803_opencode\04_功能模組庫_Level2_Modules\embodied_world_model\
│
├── 📜 README.md                                # 【首頁總綱】模組全景總綱、B2B 具身智慧治理提案與全域檔案結構備註清冊
├── ⚙️ pyproject.toml                           # 【環境配置】Python 專案構建標準 (Python >=3.10)
├── 📋 requirements.txt                         # 【依賴清單】生產環境核心相依套件 (pydantic, pyyaml, pytest)
├── 🛠️ act1_make_embodied_drawers.py            # 【第一動腳本】具身世界模型抽屜拓撲定錨腳本 (§3.4.40)
├── 🛠️ act2_write_embodied_specs.py             # 【第二動腳本】四圖一表規格與白皮書先行落盤腳本 (§3.4.40)
│
├── 📂 docs/                                    # 【規範天卷抽屜】Step 1 頂層具身世界模型規格與白皮書抽屜
│   ├── SPEC_EMBODIED_WORLD.md                 # 滿血四圖一表白皮書 (架構拓撲/推演時序/FSM狀態/ASIL-D安全邊界)
│   ├── B2B_PURCHASE_PROPOSAL.md                # 企業客戶與具身研發長專用：世界模型預判方案與採購報價矩陣
│   └── TABLE_01_DEFENSE_MATRIX.md             # 表一：具身世界模型防禦矩陣 (1.85us 延遲/50GB熔斷速查表)
│
├── 📂 diagrams/                                # 【好萊塢圖資抽屜】Mermaid 向量圖資原始碼 (純圓弧標籤，0 cloneNode 報錯)
│   ├── 01_system_topology.mmd                 # 圖一：具身智慧與世界模型總體拓撲圖原始碼 (graph TD)
│   ├── 02_agent_sequence.mmd                  # 圖二：隱空間流形預判與物理對弈時序圖原始碼 (sequenceDiagram)
│   ├── 03_fsm_state_machine.mmd               # 圖三：動態推演狀態機 (Nominal/Prediction/Intervention stateDiagram-v2)
│   ├── 04_security_boundary.mmd               # 圖四：物理幻覺漂移與 50GB 顯存硬熔斷防護圖原始碼 (graph LR)
│   └── 05_defense_matrix_table.mmd            # 表一：系統防禦矩陣圖資原始碼 (Markdown Table 向量)
│
├── 📂 src/                                     # 【代碼實體抽屜】Step 2 雙軌代碼雙核心生產實體抽屜
│   ├── __init__.py                             # 公開介面導出 (導出 EmbodiedWorldRunner 外殼狀態機)
│   ├── runner.py                               # 軌道 A 外殼狀態機 (Phase 1~4 全生命週期守護、Nonce 巡檢、VRAM 監控與看門狗)
│   ├── kernels/                                # 底層硬體加速微內核抽屜 (Track B 硬體層)
│   │   ├── __init__.py                         # 算子公開導出
│   │   └── embodied_kernel.py                  # 軌道 B 核心 1：Triton 1024 維隱空間流形張量算子 (<= 1.85us)
│   └── engine/                                 # 具身世界模型引擎抽屜 (Track B 算法層)
│       ├── __init__.py                         # 引擎公開導出
│       └── embodied_engine.py                  # 軌道 B 核心 2：跨構型物理自對弈、隱空間漂移檢測與動態阻尼引擎
│
├── 📂 tests/                                   # 【雙驗收抽屜】Step 3 原子閉環四大門禁與 Step 4 黑盒任務驗收套件
│   ├── __init__.py                             # 測試套件導出
│   ├── task_spec.yaml                          # 【Step 4 邊界宣告】具身世界模型任務規格與 50GB 熔斷門檻設定
│   ├── test_embodied_closure.py                # 【Step 3 四大門禁】純 ASCII 英文單元測試 (§3.4.24)
│   └── run_test_task.py                        # 【Step 4 黑盒驗收】雙場景端到端壓測 (Scenario A/B)
│
└── 📂 assets/                                  # 【資產庫存抽屜】測資與 WORM 審計收執保險庫
    └── audit_receipts/                         # WORM 不可篡改審計收執保險庫
        ├── .gitkeep                            # Git 0 位元組佔位保全標籤
        └── WORM-EMBODIED-XXXXXXXXXXXX.json      # 物理清零 (0xAA->0x00) 與世界模型推演之收執憑證
```

---

## 🏛️ 規格天卷與企業具身智慧治理提案
- 完整技術規格與四圖一表請參閱 [docs/SPEC_EMBODIED_WORLD.md](docs/SPEC_EMBODIED_WORLD.md)。
- 企業具身智慧與機器人世界模型升級方案請參閱 [docs/B2B_PURCHASE_PROPOSAL.md](docs/B2B_PURCHASE_PROPOSAL.md)。
