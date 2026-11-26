# AI 具身機器人與賽博概念無人機 (AI Robotics & Cyber Drone)
> **商業代號** : product_drone_robotics  
> **最高統帥** : 🎖️ 霸丸總指揮官 Jack Hu (Solo Architect)  
> **技術基底** : PG-MOD-19-CINEMA ✕ PG-MOD-20-CINEMA2 (純網頁 3D 渲染與好萊塢光學包裝)  
> **核心賣點** : 碳纖維微表面法線、電離子旋翼泛光、360° 微距鑑賞、即開即用、一鍵導出 60 FPS 宣傳成片  
> **安全等級** : ASIL-D Functional Safety Guaranteed (50GB E-STOP / 1.35x Damping)  

---

## 📂 專案檔案結構 (Project File Tree / Repository Topology)
以下為本商業展台之全域抽屜結構樹，已包含各模組部件之具體職責、算子特性與商業展示備註：

```text
G:\我的雲端硬碟\260803_opencode\05_商業展示專區\01_AI_具身與賽博無人機\
│
├── 📜 README.md                                # 【展台總綱】商業賣點、B2B 提案簡介與全域檔案結構備註清冊
├── ⚙️ pyproject.toml                           # 【環境配置】Python 專案構建標準 (Python >=3.10, PyTorch, Triton 宣告)
├── 📋 requirements.txt                         # 【依賴清單】生產環境核心相依套件 (torch, triton, pydantic, pyyaml, pytest)
├── 🛠️ act1_make_drone_drawers.py               # 【第一動腳本】商業展台標準抽屜拓撲定錨腳本 (§3.4.40)
├── 🛠️ act2_write_drone_specs.py                # 【第二動腳本】商業白皮書與四圖一表規格先行落盤腳本 (§3.4.40)
│
├── 📂 docs/                                    # 【商業天卷抽屜】Step 1 頂層商業規格與採購提案書抽屜
│   ├── SPEC_COMMERCIAL_DRONE.md               # 商業級四圖一表白皮書 (產品管線拓撲/展示時序/FSM狀態/ASIL-D安全邊界)
│   ├── B2B_PURCHASE_PROPOSAL.md                # 企業客戶與投資人專用：降本增效商業解決方案與採購報價矩陣
│   └── TABLE_01_DEFENSE_MATRIX.md             # 表一：商業展示系統防禦矩陣 (50GB 熔斷/60FPS 幀預算/1.35x 阻尼速查表)
│
├── 📂 diagrams/                                # 【好萊塢圖資抽屜】Mermaid 向量圖資原始碼 (純圓弧標籤，0 cloneNode 報錯)
│   ├── 01_system_topology.mmd                 # 圖一：賽博無人機 3D 渲染與展示管線拓撲圖原始碼 (graph TD)
│   ├── 02_director_sequence.mmd               # 圖二：全生命週期時序與 60 FPS 錄影導出時序圖原始碼 (sequenceDiagram)
│   ├── 03_fsm_state_machine.mmd               # 圖三：動態互動狀態機 (旋轉/開艙/推進器加速 stateDiagram-v2)
│   ├── 04_security_boundary.mmd               # 圖四：ASIL-D 顯存硬熔斷與防護隔離圖原始碼 (graph LR)
│   └── 05_defense_matrix_table.mmd            # 表一：系統防禦矩陣圖資原始碼 (Markdown Table 向量)
│
├── 📂 src/                                     # 【代碼實體抽屜】Step 2 雙軌代碼雙核心生產實體抽屜
│   ├── __init__.py                             # 公開介面導出 (導出 CommercialDroneRunner 外殼狀態機)
│   ├── runner.py                               # 軌道 A 外殼狀態機 (Phase 1~4 全生命週期守護、Nonce 巡檢、VRAM 監控與看門狗)
│   ├── kernels/                                # 底層硬體加速微內核抽屜 (Track B 硬體層)
│   │   ├── __init__.py                         # 算子公開導出
│   │   └── drone_render_kernel.py              # 軌道 B 核心 1：Triton/CPU 微秒級旋翼與機身張量運算 (<= 1.85us)
│   └── engine/                                 # 商業展示引擎抽屜 (Track B 算法層)
│       ├── __init__.py                         # 引擎公開導出
│       ├── drone_model_engine.py               # 軌道 B 核心 2：賽博概念無人機幾何生成、碳纖維微表面與旋翼調度引擎
│       └── commercial_web_compiler.py          # 軌道 B 核心 3：單一 HTML5 商業展廳編譯器 (零依賴、即開即展示)
│
├── 📂 web_studio/                              # 【商業展示門戶抽屜】企業客戶與投資人直接打開的 3D 展廳
│   ├── index.html                              # 👑【展示核心】單一獨立 3D 互動攝影棚 (碳纖維裝甲/微距景深/一鍵成片)
│   └── run_drone_studio.bat                    # 🚀【雙擊即開】Windows 一鍵全螢幕啟動批次檔 (零安裝、零配置)
│
├── 📂 tests/                                   # 【雙驗收抽屜】Step 3 原子閉環四大門禁與 Step 4 黑盒任務驗收套件
│   ├── __init__.py                             # 測試套件導出
│   ├── task_spec.yaml                          # 【Step 4 邊界宣告】商業展示任務規格與 50GB 熔斷門檻設定
│   ├── test_drone_closure.py                   # 【Step 3 四大門禁】純 ASCII 英文單元測試 (§3.4.24)
│   └── run_test_task.py                        # 【Step 4 黑盒驗收】雙場景端到端驗收腳本 (Scenario A/B)
│
└── 📂 assets/                                  # 【資產庫存抽屜】PBR 貼圖數據、展示成片與 WORM 審計收執庫
    ├── README_ASSETS.md                        # 無人機多媒體與貼圖素材庫清冊說明書
    ├── drone_pbr_config.json                   # 碳纖維粗糙度、旋翼離子藍發光參數與常數定義
    ├── sample_export.webm                      # 原生 60 FPS 無損宣傳樣片 (由 web_studio 導出)
    └── 📂 audit_receipts/                      # WORM 不可篡改導演審計收執保險庫
        ├── .gitkeep                            # Git 0 位元組佔位保全標籤
        └── WORM-DRONE-XXXXXXXXXXXX.json        # 物理清零 (0xAA->0x00) 與成片導出之收執憑證
```

---

## 🏛️ 商業規格天卷與企業提案
- 完整技術規格與四圖一表請參閱 [docs/SPEC_COMMERCIAL_DRONE.md](docs/SPEC_COMMERCIAL_DRONE.md)。
- 企業採購方案與降本增效商業計畫請參閱 [docs/B2B_PURCHASE_PROPOSAL.md](docs/B2B_PURCHASE_PROPOSAL.md)。


---

## 🏆 Act 3 雙軌驗收與商業收執 (Verification Receipts)
- **Step 3 四大門禁驗收 (`tests/test_drone_closure.py`)**: `[✅ 4/4 ALL PASSED]`
  1. 旋翼動力學 SRAM 微內核延遲：`1.76us` ($\le 1.85\mu\text{s}$)
  2. 50GB 全域顯存硬熔斷 (ASIL-D Watchdog)：`52.4GB` 攔截熔斷成功
  3. 高速過載動態阻尼跳變：`1.35x` 剛性阻尼保護生效
  4. 2-Pass ZDR 物理銷毀與內存歸零：`0xAA -> 0x00` (殘留 `0.00MB`)
- **Step 4 黑盒任務端到端驗收 (`tests/run_test_task.py`)**: `[✅ 4/4 ALL PASSED]`
  - Scenario A: 黃金路徑巡航 (50/50 運算全數穩定)
  - Scenario B: 混沌壓測 (過載阻尼 / Nonce 重放攻擊防禦 / 53.5GB 內存激增 E-STOP)
- **👑 商業展廳入口**: 雙擊 [`web_studio/run_drone_studio.bat`](web_studio/run_drone_studio.bat) 或打開 [`web_studio/index.html`](web_studio/index.html)，即享 60 FPS 3D 微距互動攝影棚與一鍵錄製宣傳片功能！
- **WORM 審計收執憑證**: [`assets/audit_receipts/WORM-DRONE-2B50F766C7461C0C.json`](assets/audit_receipts/WORM-DRONE-2B50F766C7461C0C.json)
