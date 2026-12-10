# PG-MOD-FACTORY :: 模組化自舉建構與雙工法引擎 (Sovereign Module Fabricator)
> **模組代號** : PG-MOD-FACTORY  
> **最高統帥** : 🎖️ 霸丸總指揮官 Jack Hu (Solo Architect)  
> **核心功能** : §3.4.40 三動工法自動化、LAW-ENG-09 鏡像沙盒隔離、原子遷移真身封頂  
> **安全等級** : ASIL-D Functional Safety Guaranteed (50GB VRAM E-STOP / 1.35x Damping)  

---

## 📂 專案檔案結構 (Project File Tree / Repository Topology)
以下為本軍工廠模組之全域抽屜結構樹，已包含各部件之具體職責與防禦備註：

```text
C:\Users\User\mirror_sandbox\module_sovereign_fabricator\
│
├── 📜 README.md                                # 【首頁總綱】PG-MOD-FACTORY 模組全景與架構清冊備註
├── ⚙️ pyproject.toml                           # 【環境配置】Python 專案構建標準 (Python >=3.10)
├── 📋 requirements.txt                         # 【依賴清單】生產環境核心相依套件 (pydantic, pyyaml, pytest)
├── 🛠️ build_factory_step1.py                   # 【第一動腳本】本機沙盒抽屜拓撲定錨腳本 (§3.4.40)
├── 🛠️ build_factory_step2.py                   # 【第二動腳本】四圖一表白皮書與架構落盤腳本 (§3.4.40)
│
├── 📂 docs/                                    # 【規範天卷抽屜】Step 1 頂層模組化自舉規格白皮書抽屜
│   ├── SPEC_MODULE_FACTORY.md                  # 滿血四圖一表白皮書 (拓撲/時序/狀態機/ASIL-D安全邊界)
│   ├── B2B_PURCHASE_PROPOSAL.md                # 企業級自動化軍工廠升級方案與採購報價矩陣
│   └── TABLE_01_DEFENSE_MATRIX.md             # 表一：軍工廠防禦矩陣 (1.85us 延遲/50GB熔斷速查表)
│
├── 📂 diagrams/                                # 【好萊塢圖資抽屜】Mermaid 向量圖資原始碼 (純圓弧標籤，0 cloneNode 報錯)
│   ├── 01_system_topology.mmd                 # 圖一：軍工廠總體拓撲架構圖原始碼 (graph TD)
│   ├── 02_agent_sequence.mmd                  # 圖二：模組自舉與沙盒隔離時序圖原始碼 (sequenceDiagram)
│   ├── 03_fsm_state_machine.mmd               # 圖三：沙盒建置到真身遷移狀態機 (stateDiagram-v2)
│   ├── 04_security_boundary.mmd               # 圖四：鏡像隔離與顯存硬熔斷防護圖原始碼 (graph LR)
│   └── 05_defense_matrix_table.mmd            # 表一：系統防禦矩陣圖資原始碼 (Markdown Table 向量)
│
├── 📂 src/                                     # 【代碼實體抽屜】Step 2 雙軌代碼雙核心生產實體抽屜
│   ├── __init__.py                             # 公開介面導出 (導出 SovereignFactoryRunner 外殼狀態機)
│   ├── runner.py                               # 軌道 A 外殼狀態機 (Phase 1~4 全生命週期守護與看門狗)
│   ├── kernels/                                # 底層硬體加速微內核抽屜 (Track B 硬體層)
│   │   ├── __init__.py                         # 算子公開導出
│   │   └── factory_kernel.py                   # 軌道 B 核心 1：Triton 向量自舉算子 (<= 1.85us)
│   └── engine/                                 # 自動化 fabricator 核心引擎抽屜 (Track B 算法層)
│       ├── __init__.py                         # 引擎公開導出
│       └── fabricator_engine.py                # 軌道 B 核心 2：沙盒動態建立與原子遷移引擎
│
├── 📂 tests/                                   # 【雙驗收抽屜】Step 3 原子閉環四大門禁與 Step 4 黑盒任務驗收套件
│   ├── __init__.py                             # 測試套件導出
│   ├── task_spec.yaml                          # 【Step 4 邊界宣告】軍工廠任務規格與 50GB 熔斷門檻設定
│   ├── test_factory_closure.py                 # 【Step 3 四大門禁】純 ASCII 英文單元測試 (§3.4.24)
│   └── run_test_task.py                        # 【Step 4 黑盒驗收】雙場景端到端壓測 (Scenario A/B)
│
└── 📂 assets/                                  # 【資產庫存抽屜】測資與 WORM 審計收執保險庫
    └── audit_receipts/                         # WORM 不可篡改審計收執保險庫
        ├── .gitkeep                            # Git 0 位元組佔位保全標籤
        └── WORM-FACTORY-XXXXXXXXXXXX.json       # 物理清零與模組封頂之收執憑證
```

---

## 🏛️ 規格天卷與自動化自舉治理提案
- 完整技術規格與四圖一表請參閱 [docs/SPEC_MODULE_FACTORY.md](docs/SPEC_MODULE_FACTORY.md)。
- 企業自動化軍工廠升級方案請參閱 [docs/B2B_PURCHASE_PROPOSAL.md](docs/B2B_PURCHASE_PROPOSAL.md)。
