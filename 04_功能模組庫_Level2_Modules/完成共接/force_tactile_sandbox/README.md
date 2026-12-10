# PG-MOD-15-FORCE :: Force-based Tactile Damping Sandbox
> **核心規格** : FM-VLA Force-Memory Engine ✕ Single-Microsecond SRAM Force Kernel  
> **最高統帥** : 🎖️ 霸丸總指揮官 Jack Hu (Solo Architect)  
> **安全等級** : ASIL-D Functional Safety Guaranteed (85Nm E-STOP / 1.35x Damping)  

---

## 📂 專案檔案結構 (Project File Tree / Repository Topology)
以下為本模組之全域抽屜結構樹，已包含各模組部件之具體職責、算子特性與安全邊界備註：

```text
G:\我的雲端硬碟\260803_opencode\04_功能模組庫_Level2_Modules\force_tactile_sandbox\
│
├── 📜 README.md                                # 【首頁總綱】模組全景總綱 (FM-VLA 力觸覺記憶 ✕ 1.35x 剛性幾何阻尼 ✕ 檔案結構備註)
├── ⚙️ pyproject.toml                           # 【環境配置】Python 專案構建標準 (Python >=3.10, PyTorch, Triton 依賴宣告)
├── 📋 requirements.txt                         # 【依賴清單】生產環境核心相依套件 (torch, triton, pydantic, pyyaml, pytest)
├── 🛠️ act1_make_mod15_drawers.py               # 【第一動】抽屜骨架定錨腳本 (§3.4.40)
├── 🛠️ act2_write_mod15_specs.py                # 【第二動】四圖一表規格白皮書先行腳本 (§3.4.40)
│
├── 📂 docs/                                    # 【規格天卷抽屜】Step 1 頂層四圖一表規格說明天卷抽屜 (§3.4.38)
│   ├── SPEC_15_Force_Tactile_Sandbox.md        # 滿血四圖一表白皮書 (含 FM-VLA 力矩流、拓撲圖、時序圖、狀態圖、熔斷圖與目錄映射)
│   ├── ARCHITECTURE_WHITEPAPER.md             # 車規級微牛頓力觸覺反饋、接觸力學與剛性阻尼架構白皮書
│   └── TABLE_01_DEFENSE_MATRIX.md             # 表一防禦矩陣 (85Nm 紅線/微牛頓解算/50GB 熔斷/ASIL-D 等級速查表)
│
├── 📂 diagrams/                                # 【好萊塢圖資抽屜】Mermaid 向量圖資原始碼抽屜 (好萊塢級高精渲染)
│   ├── 01_system_topology.mmd                 # 圖一：FM-VLA 力觸覺記憶流向與總體拓撲圖原始碼 (graph TD)
│   ├── 02_agent_sequence.mmd                  # 圖二：微秒級力矩解算與阻尼動態介入時序圖原始碼 (sequenceDiagram)
│   ├── 03_fsm_state_machine.mmd               # 圖三：接觸剛度動態躍遷狀態機圖原始碼 (1.00x -> 1.35x stateDiagram-v2)
│   ├── 04_security_boundary.mmd               # 圖四：力矩超載預警、VRAM 50GB 熔斷與安全邊界圖原始碼 (graph LR)
│   └── 05_defense_matrix_table.mmd            # 表一：系統防禦矩陣圖資原始碼 (Markdown Table 向量)
│
├── 📂 src/                                     # 【代碼實體抽屜】Step 2 雙軌代碼雙核心生產實體抽屜
│   ├── __init__.py                             # 公開介面導出 (導出 ForceTactileRunner 外殼狀態機)
│   ├── runner.py                               # 軌道 A 外殼狀態機 (Phase 1~4 全生命週期守護、Nonce 巡檢、VRAM 監控與看門狗)
│   │                                           #   ├── _phase1_ingress (力傳感 Ingress Nonce 驗證與 50GB 顯存硬前檢)
│   │                                           #   ├── _phase2_staging (Pinned L1 SRAM 力矩緩存原位排程)
│   │                                           #   ├── _phase3_compute (FM-VLA 富接觸預測與 1.35x 幾何阻尼動態仲裁)
│   │                                           #   └── _phase4_governance (2-Pass ZDR 物理覆寫清零與 WORM 存證簽發)
│   ├── kernels/                                # 底層硬體加速微內核抽屜 (Track B 硬體層)
│   │   ├── __init__.py                         # 算子公開導出
│   │   └── force_triton_kernel.py              # 軌道 B 核心 1：Triton 微秒級法向力/剪切力解算器 (L1 SRAM 原位計算 <= 1.85us)
│   └── engine/                                 # 具身力觸覺記憶引擎抽屜 (Track B 算法層)
│       ├── __init__.py                         # 引擎公開導出
│       └── fm_vla_memory_engine.py             # 軌道 B 核心 2：FM-VLA 富接觸力矩歷史回放、時序特徵評估與能量預測引擎
│
├── 📂 tests/                                   # 【雙驗收抽屜】Step 3 原子閉環四大門禁與 Step 4 黑盒任務驗收套件
│   ├── __init__.py                             # 測試套件導出
│   ├── task_spec.yaml                          # 【Step 4 邊界宣告】黑盒任務規格、85Nm 抱閘門檻與混沌注入參數配置
│   ├── test_force_closure.py                   # 【Step 3 四大門禁】純 ASCII 英文單元測試 (§3.4.24)：
│   │                                           #   ├── [TEST 1] Nominal Force Latency Check (<= 1.85us SRAM 延遲)
│   │                                           #   ├── [TEST 2] 50GB Global VRAM Meltdown Trip (硬熔斷阻斷)
│   │                                           #   ├── [TEST 3] Force Overload (>85Nm) 1.35x Damping Jump (剛性阻尼躍遷)
│   │                                           #   └── [TEST 4] 2-Pass ZDR Memory Purge & WORM Receipt (物理覆寫銷毀)
│   └── run_test_task.py                        # 【Step 4 黑盒驗收】雙場景端到端驗收腳本：
│                                               #   ├── Scenario A: 黃金基準名義微牛頓抓取裝配壓測 (50 Runs 連續穩定)
│                                               #   └── Scenario B: 極限混沌故障注入壓測 (力矩超載/關節撕裂/顯存熔斷)
│
└── 📂 assets/                                  # 【資產庫存抽屜】力觸覺幾何配置、測試數據庫與 WORM 審計收執庫
    ├── README_ASSETS.md                        # 力觸覺素材庫清冊說明書
    ├── force_sensor_calib.json                 # 六維力傳感器剛度矩陣、接觸閾值與靜態標定參數
    ├── nominal_tactile_sample.json             # 60Hz 名義柔順裝配六維力矩基準時序樣本 (Baseline)
    ├── overload_collision_sample.json          # 極限碰撞剪切力過載故障注入樣本 (>85Nm 觸發源)
    └── 📂 audit_receipts/                      # WORM 不可篡改力控審計收執保險庫
        ├── .gitkeep                            # Git 0 位元組佔位保全標籤
        └── WORM-FORCE-XXXXXXXXXXXX.json        # 物理清零 (0xAA->0x00) 與力矩阻尼通過之收執憑證
```

---

## 🏛️ 核心架構白皮書 (Whitepaper)
完整技術規格與四圖一表請參閱 [docs/SPEC_15_Force_Tactile_Sandbox.md](docs/SPEC_15_Force_Tactile_Sandbox.md)。
