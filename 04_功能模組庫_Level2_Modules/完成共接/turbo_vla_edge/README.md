# PG-MOD-16-TURBO :: Turbo-VLA Edge Inference Engine
> **核心規格** : Sub-1GB VRAM Extreme Edge VLA ✕ 32Hz Speculative Action Streamer  
> **最高統帥** : 🎖️ 霸丸總指揮官 Jack Hu (Solo Architect)  
> **安全等級** : ASIL-D Automotive Functional Safety Guaranteed  

---

## 📂 專案檔案結構 (Project File Tree / Repository Topology)
以下為本模組之全域抽屜結構樹，已包含各模組部件之具體職責、算子特性與安全邊界備註：

```text
G:\我的雲端硬碟\260803_opencode\04_功能模組庫_Level2_Modules\turbo_vla_edge\
│
├── 📜 README.md                                # 【首頁總綱】模組全景總綱 (TurboVLA 32Hz ✕ Sub-1GB VRAM ✕ 檔案結構詳細備註)
├── ⚙️ pyproject.toml                           # 【環境配置】Python 專案構建標準 (Python >=3.10, PyTorch, Triton 邊緣依賴)
├── 📋 requirements.txt                         # 【依賴清單】生產環境核心套件 (torch, triton, pydantic, pyyaml, pytest)
├── 🛠️ act1_make_mod16_drawers.py               # 【第一動腳本】7 大標準抽屜骨架定錨腳本 (§3.4.40)
├── 🛠️ act2_write_mod16_specs.py                # 【第二動腳本】四圖一表規格白皮書先行落盤腳本 (§3.4.40)
│
├── 📂 docs/                                    # 【規格天卷抽屜】Step 1 頂層四圖一表架構白皮書抽屜 (§3.4.38)
│   ├── SPEC_16_Turbo_VLA_Edge.md               # 滿血四圖一表白皮書 (含 32Hz 推測推理流、拓撲圖、時序圖、狀態圖、熔斷圖與目錄映射)
│   ├── ARCHITECTURE_WHITEPAPER.md             # 車載邊緣極限輕量化具身大腦與推測性動作採樣技術說明書
│   └── TABLE_01_DEFENSE_MATRIX.md             # 表一防禦矩陣 (1GB 顯存紅線/32Hz 延遲邊界/ASIL-D 車規安全速查表)
│
├── 📂 diagrams/                                # 【好萊塢圖資抽屜】Mermaid 向量圖資原始碼抽屜 (好萊塢級高精渲染)
│   ├── 01_system_topology.mmd                 # 圖一：TurboVLA 32Hz 邊緣推測推理與架構拓撲圖原始碼 (graph TD)
│   ├── 02_agent_sequence.mmd                  # 圖二：31.25ms 實時動作採樣與事件流時序圖原始碼 (sequenceDiagram)
│   ├── 03_fsm_state_machine.mmd               # 圖三：推測命中與 1.35x 回滾阻尼狀態機原始碼 (stateDiagram-v2)
│   ├── 04_security_boundary.mmd               # 圖四：顯存 1GB/2GB 階梯熔斷與安全邊界圖原始碼 (graph LR)
│   └── 05_defense_matrix_table.mmd            # 表一：系統資源調配與防禦矩陣圖資原始碼 (Markdown Table 向量)
│
├── 📂 src/                                     # 【代碼實體抽屜】Step 2 雙軌代碼雙核心生產實體抽屜
│   ├── __init__.py                             # 公開介面導出 (導出 TurboVLAEdgeRunner 外殼狀態機)
│   ├── runner.py                               # 軌道 A 外殼狀態機 (Phase 1~4 全生命週期看門狗、32Hz 節拍監控與 VRAM 警戒)
│   │                                           #   ├── _phase1_ingress (視覺多模態 Ingress、Nonce 防重放與 1GB 顯存硬前檢)
│   │                                           #   ├── _phase2_staging (Pinned SRAM 零拷貝邊緣量化張量排程)
│   │                                           #   ├── _phase3_compute (32Hz 推測動作解碼與 1.35x 剛性幾何阻尼仲裁)
│   │                                           #   └── _phase4_governance (2-Pass ZDR 物理覆寫清零與 WORM 存證簽發)
│   ├── kernels/                                # 底層硬體加速微內核抽屜 (Track B 硬體層)
│   │   ├── __init__.py                         # 算子導出
│   │   └── turbo_speculative_kernel.py         # 軌道 B 核心 1：Triton 4-bit/8-bit 推測動作採樣微內核 (<= 1.85us SRAM)
│   └── engine/                                 # 邊緣具身推測引擎抽屜 (Track B 算法層)
│       ├── __init__.py                         # 引擎導出
│       └── speculative_vla_engine.py           # 軌道 B 核心 2：32Hz 輕量化推測性 VLA 動作滾動與置信度仲裁引擎 (<1GB VRAM)
│
├── 📂 tests/                                   # 【雙驗收抽屜】Step 3 原子閉環四大門禁與 Step 4 黑盒任務驗收套件
│   ├── __init__.py                             # 測試套件導出
│   ├── task_spec.yaml                          # 【Step 4 邊界宣告】車載任務規格 (32Hz 幀率門檻、1GB 顯存紅線與混沌參數)
│   ├── test_turbo_closure.py                   # 【Step 3 四大門禁】純 ASCII 英文單元測試 (§3.4.24)：
│   │                                           #   ├── [TEST 1] Nominal 32Hz Inference Latency (<= 31.25ms & SRAM <= 1.85us)
│   │                                           #   ├── [TEST 2] Sub-1GB VRAM Violation Trip (2.0GB Hard E-STOP 熔斷)
│   │                                           #   ├── [TEST 3] Speculative Action Drift 1.35x Damping Jump (推測漂移阻尼跳轉)
│   │                                           #   └── [TEST 4] 2-Pass ZDR Memory Purge & WORM Receipt (物理清零與收執)
│   └── run_test_task.py                        # 【Step 4 黑盒驗收】雙場景端到端驗收腳本：
│                                               #   ├── Scenario A: 50 輪 32Hz 連續穩定推測動作輸出 (VRAM < 1.0GB)
│                                               #   └── Scenario B: 極限混沌壓測 (顯存暴漲/推測崩塌/重放攻擊熔斷)
│
└── 📂 assets/                                  # 【資產庫存抽屜】邊緣量化配置、測試數據庫與 WORM 審計收執庫
    ├── README_ASSETS.md                        # 車載邊緣素材庫清冊說明書
    ├── turbo_quant_config.json                 # 4-bit INT4 量化權重參數與顯存配額限制 (Max: 1024 MB)
    ├── nominal_action_sample.json              # 32Hz 名義連續推測動作時序樣本 (Baseline)
    ├── chaos_speculative_sample.json           # 推測崩塌與動作發散之故障注入樣本 (Trigger 1.35x Damping)
    └── 📂 audit_receipts/                      # WORM 不可篡改車載邊緣審計收執保險庫
        ├── .gitkeep                            # Git 0 位元組佔位保全標籤
        └── WORM-TURBO-XXXXXXXXXXXX.json        # 物理清零 (0xAA->0x00) 與 32Hz 邊緣驗收合格憑證
```

---

## 🏛️ 核心架構白皮書 (Whitepaper)
完整技術規格與四圖一表請參閱 [docs/SPEC_16_Turbo_VLA_Edge.md](docs/SPEC_16_Turbo_VLA_Edge.md)。
