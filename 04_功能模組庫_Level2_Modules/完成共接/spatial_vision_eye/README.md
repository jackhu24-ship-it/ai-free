# PG-MOD-18-EYE :: Spatial Vision Brain Eye
> **核心規格** : PointWorld 3DGS Gaussian Splatting ✕ Depth-Informed VLA Nexus  
> **最高統帥** : 🎖️ 霸丸總指揮官 Jack Hu (Solo Architect)  
> **安全等級** : ASIL-D Functional Safety Guaranteed (50GB Meltdown / 1.35x Damping)  

---

## 📂 專案檔案結構 (Project File Tree / Repository Topology)
以下為本模組之全域抽屜結構樹，已包含各模組部件之具體職責、算子特性與安全邊界備註：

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

---

## 🏛️ 核心架構白皮書 (Whitepaper)
完整技術規格與四圖一表請參閱 [docs/SPEC_18_Spatial_Vision_Eye.md](docs/SPEC_18_Spatial_Vision_Eye.md)。
