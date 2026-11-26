# PG-MOD-14-PHYS2 :: Physical World 2.0 Self-Play Sandbox
> **規格標準** : V-JEPA 2-AC Latent Energy Landscape ✕ Single-Microsecond SRAM Microkernel  
> **最高統帥** : 🎖️ 霸丸總指揮官 Jack Hu (Solo Architect)  
> **安全等級** : ASIL-D Functional Safety Guaranteed  

---

## 📂 專案檔案結構 (Project File Tree / Repository Topology 2.0)
```text
G:\我的雲端硬碟\260803_opencode\04_功能模組庫_Level2_Modules\physical_world_vjepa\
│
├── 📜 README.md                                # 模組全景總綱 (V-JEPA 2-AC ✕ SRAM 2.0 規格)
├── ⚙️ pyproject.toml                           # 專案環境依賴 (Python >=3.10, PyTorch, Triton)
├── 📋 requirements.txt                         # 核心相依套件 (torch, triton, pydantic, pyyaml, pytest)
├── 🛠️ upgrade_to_v2.py                         # 統帥專屬極簡兩步走 2.0 一鍵升級建置器 (§3.4.37)
│
├── 📂 docs/                                    # 【Step 1：四圖一表規格白皮書天卷 (§3.4.38)】
│   ├── SPEC_14_VJepa_Physical_World.md         # 滿血四圖一表 2.0 白皮書 (含 V-JEPA 2-AC 能量矩陣)
│   ├── ARCHITECTURE_WHITEPAPER.md             # 廣播級具身智能與物理自對弈沙盒架構說明書
│   └── TABLE_01_DEFENSE_MATRIX.md             # 表一：系統資源調配、臨界邊界與防禦矩陣表 (VS Code 版)
│
├── 📂 diagrams/                                # 【好萊塢視覺 Mermaid 向量圖資原始檔抽屜】
│   ├── 01_system_topology.mmd                 # 圖一：系統總體架構與拓撲圖原始碼 (V-JEPA 2-AC 拓撲)
│   ├── 02_agent_sequence.mmd                  # 圖二：微秒級全生命週期時序原始碼 (能量地形圖時序)
│   ├── 03_fsm_state_machine.mmd               # 圖三：阻尼動態狀態圖原始碼 (1.35x 剛性跳轉狀態機)
│   ├── 04_security_boundary.mmd               # 圖四：安全邊界與顯存熔斷圖原始碼 (ASIL-D 50GB 熔斷)
│   └── 05_defense_matrix_table.mmd            # 表一：系統防禦矩陣圖原始碼
│
├── 📂 src/                                     # 【Step 2：雙軌代碼雙核心實體】
│   ├── __init__.py                             # 公開接口導出 (PhysicalWorldRunner 2.0)
│   ├── runner.py                               # 軌道 A 外殼狀態機 (Phase 1~4 全生命週期看門狗)
│   ├── kernels/                                # 底層硬體加速算子抽屜 (Track B)
│   │   ├── __init__.py
│   │   ├── sram_triton_kernel.py               # 軌道 B 核心 1：基礎單微秒 SRAM 融合算子 (<=1.85us)
│   │   └── sram_triton_energy_kernel.py        # 軌道 B 核心 1 (2.0)：Triton 單微秒原位能量損失微內核
│   └── engine/                                 # 具身動力學自對弈引擎抽屜 (Track B)
│       ├── __init__.py
│       ├── vjepa_selfplay_engine.py            # 軌道 B 核心 2：基礎潛在流形預測引擎
│       └── vjepa2_ac_energy_landscape.py       # 軌道 B 核心 2 (2.0)：V-JEPA 2-AC 動作條件能量地形圖引擎
│
├── 📂 tests/                                   # 【Step 3 & Step 4：黃金雙驗收套件】
│   ├── __init__.py
│   ├── task_spec.yaml                          # 【Step 4 邊界宣告】黑盒任務規格與混沌注入參數
│   ├── test_vjepa_closure.py                   # 【Step 3 2.0 原子閉環四大門禁 (§3.4.24 純 ASCII)】
│   └── run_test_task.py                        # 【Step 4 黑盒任務驗收】(Scenario A/B)
│
└── 📂 assets/                                  # 【沙盒數據庫、好萊塢視覺與 WORM 存證抽屜】
    ├── README_ASSETS.md                        # 資產清冊說明書
    ├── vjepa_sandbox_config.json               # 1024 維隱空間幾何常數與 SRAM 邊界常數 (2.0-AC)
    ├── nominal_trajectory_sample.json          # 60Hz 名義運動學基準軌跡樣本 (Baseline)
    ├── chaos_overload_sample.json              # 極限碰撞故障注入軌跡樣本 (>85Nm 觸發源)
    └── 📂 audit_receipts/                      # WORM 不可篡改審計收執保險庫
        ├── .gitkeep                            # Git 目錄保全佔位
        └── WORM-VJ2-XXXXXXXXXXXX.json          # 物理清零 (0xAA->0x00) 與微秒延遲認證收執
```

---

## 🏛️ 核心架構白皮書 (Whitepaper 2.0)
完整規格與四圖一表請參閱 [docs/SPEC_14_VJepa_Physical_World.md](docs/SPEC_14_VJepa_Physical_World.md)。
