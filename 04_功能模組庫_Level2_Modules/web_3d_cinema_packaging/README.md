# PG-MOD-20-CINEMA2 :: 好萊塢極致擬真 3D 電影攝影棚與光學包裝模組
> **核心規格** : High-Fidelity Cinematic Studio & Optical Packaging Nexus  
> **最高統帥** : 🎖️ 霸丸總指揮官 Jack Hu (Solo Architect)  
> **安全等級** : ASIL-D Functional Safety Guaranteed (50GB E-STOP / 1.35x Damping)  

---

## 📂 專案檔案結構 (Project File Tree / Repository Topology)
以下為本模組之全域抽屜結構樹，已包含各模組部件之具體職責、算子特性與安全邊界備註：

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

---

## 🏛️ 核心架構白皮書 (Whitepaper)
完整技術規格與四圖一表請參閱 [docs/SPEC_20_CINEMA2_OPTICAL_PACKAGING.md](docs/SPEC_20_CINEMA2_OPTICAL_PACKAGING.md)。
