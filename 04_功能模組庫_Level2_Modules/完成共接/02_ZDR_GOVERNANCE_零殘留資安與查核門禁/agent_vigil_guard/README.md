# AI 智慧體行為邊界與防失控看門狗模組 (Agent Behavioral Boundary & Anti-Loop Watchdog)
> **模組代號** : PG-MOD-20-AGENT-VIGIL  
> **最高統帥** : 🎖️ 霸丸總指揮官 Jack Hu (Solo Architect)  
> **核心功能** : 多步驟推理沙盒隔離、非授權越權攔截、無限遞迴自動迴圈阻斷、ASIL-D 顯存硬熔斷  
> **安全等級** : ASIL-D Functional Safety Guaranteed (50GB VRAM E-STOP / 1.35x Damping)  

---

## 📂 專案檔案結構 (Project File Tree / Repository Topology)
```text
G:\我的雲端硬碟\260803_opencode\04_功能模組庫_Level2_Modules\agent_vigil_guard\
│
├── 📜 README.md                                # 【首頁總綱】模組全景總綱、B2B 安全治理提案與全域檔案結構備註清冊
├── ⚙️ pyproject.toml                           # 【環境配置】Python 專案構建標準 (Python >=3.10)
├── 📋 requirements.txt                         # 【依賴清單】生產環境核心相依套件 (pydantic, pyyaml, pytest)
├── 🛠️ act1_make_vigil_drawers.py               # 【第一動腳本】智慧體防禦抽屜拓撲定錨腳本 (§3.4.40)
├── 🛠️ act2_write_vigil_specs.py                # 【第二動腳本】四圖一表規格與白皮書先行落盤腳本 (§3.4.40)
│
├── 📂 docs/                                    # 【規範天卷抽屜】Step 1 頂層行為邊界規格與安全治理白皮書抽屜
│   ├── SPEC_AGENT_VIGIL.md                    # 滿血四圖一表白皮書 (架構拓撲/看門狗時序/FSM狀態/ASIL-D安全邊界)
│   ├── B2B_PURCHASE_PROPOSAL.md                # 企業客戶與資安長專用：AI 智慧體防失控治理方案與採購防禦報價矩陣
│   └── TABLE_01_DEFENSE_MATRIX.md             # 表一：智慧體迴圈阻斷與越權防禦矩陣 (1.85us 延遲/50GB熔斷速查表)
│
├── 📂 diagrams/                                # 【好萊塢圖資抽屜】Mermaid 向量圖資原始碼 (純化標籤，0 cloneNode 報錯)
│   ├── 01_system_topology.mmd                 # 圖一：AI 智慧體沙盒隔離與看門狗總體拓撲圖原始碼 (graph TD)
│   ├── 02_agent_sequence.mmd                  # 圖二：多步驟推理與看門狗攔截時序圖原始碼 (sequenceDiagram)
│   ├── 03_fsm_state_machine.mmd               # 圖三：動態行為狀態機 (正常/警告/熔斷/強制截斷 stateDiagram-v2)
│   ├── 04_security_boundary.mmd               # 圖四：越權訪問與 50GB 顯存硬熔斷防護圖原始碼 (graph LR)
│   └── 05_defense_matrix_table.mmd            # 表一：系統防禦矩陣圖資原始碼 (Markdown Table 向量)
│
├── 📂 src/                                     # 【代碼實體抽屜】Step 2 雙軌代碼雙核心生產實體抽屜
│   ├── __init__.py                             # 公開介面導出
│   ├── runner.py                               # 軌道 A 外殼狀態機
│   ├── kernels/                                # 底層硬體加速微內核抽屜
│   │   ├── __init__.py
│   │   └── vigil_kernel.py                     # 軌道 B 核心 1：Triton 微秒級看門狗算子 (<= 1.85us)
│   └── engine/                                 # 智慧體行為預判引擎抽屜
│       ├── __init__.py
│       └── vigil_engine.py                     # 軌道 B 核心 2：遞迴迴圈偵測與動態阻斷引擎
│
├── 📂 tests/                                   # 【雙驗收抽屜】Step 3 門禁與 Step 4 黑盒任務驗收套件
│   ├── __init__.py
│   ├── task_spec.yaml                          # 【Step 4 邊界宣告】任務規格與熔斷門檻
│   ├── test_vigil_closure.py                   # 【Step 3 四大門禁】純 ASCII 英文單元測試
│   └── run_test_task.py                        # 【Step 4 黑盒驗收】雙場景端到端壓測
│
└── 📂 assets/                                  # 【資產庫存抽屜】測資與 WORM 審計收執保險庫
    └── audit_receipts/                         # WORM 審計收執目錄
        ├── .gitkeep                            # 保留標籤
        └── WORM-VIGIL-XXXXXXXXXXXX.json        # 審計收執憑證
```
