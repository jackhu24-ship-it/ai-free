G:\我的雲端硬碟\260803_opencode\                                    # 🌐【全域唯一真理母庫 SSOT】
│
├── handoff.md                                                     # 🌐【全域總交接檔】(跨專案宏觀進度)
│
├── 00_👑_霸丸總指揮官專用特區\                                      # 👑【統帥專屬主權特區】(密碼、全庫大盤、造冊)
│   ├── 🏛️_全庫房大整理對照表與結構清單.html / .pdf
│   └── 👑_霸丸總指揮官_全網各平台帳號與密碼管理大表.md
│
├── 00_全域UI模板庫_Templates\                                      # 🎨【全域通用模板庫】(5 套 TUI 模板抽屜)
│   ├── README_Templates_Matrix.md
│   ├── TEMPLATE_01_WallStreet_Dark_Titan.md                       # 模板 1：華爾街暗夜泰坦 (經典三欄)
│   ├── TEMPLATE_02_Cyber_Command_Nexus.md                         # 模板 2：賽博指揮控制台 (上下雙層 HUD)
│   ├── TEMPLATE_03_Hacker_Dual_Engine.md                          # 模板 3：極客工程師雙軌 (IDE 代碼視窗置中)
│   ├── TEMPLATE_04_Quadratic_Citadel.md                           # 模板 4：四象限防禦堡壘 (2x2 對稱抗脆弱)
│   └── TEMPLATE_05_Panoramic_Cockpit.md                           # 模板 5：全景沉浸駕駛艙 (大走勢圖全寬大盤)
│
├── 99_歷史歸檔與暫存庫\                                             # 📦【歷史冷備份庫】(舊版經驗值封存)
│   └── 00_憲法歷史歸檔\
│       └── AGENTS_legacy_backup_540lines.md                       # 舊版 540 行完整法典 (已安全冷藏)
│
└── 03_研發專區\
    └── PHANTOM_GRID_Aria_Titan\                                   # 👑【當前神兵專案唯一真身根目錄】
        │
        ├── handoff.md                                             # 🎯【核心交接檔】(開機第一動必讀斷點，已刻 M260 鋼印)
        ├── AGENTS.md                                              # 📜【部隊編制總路由法典】(~185 行四圖一表 + 專項指針)
        ├── phantom_global_config.yaml                             # 🌐【全域主設定檔】(Token 雙硬界、四沙盒註名)
        ├── Cargo.toml                                             # 🦀 Rust 頂層 Cargo Workspace 設定檔
        │
        ├── 00_System\Standards\                                   # 📚【外部專項手冊抽屜】(哥提議的按需讀取專用庫)
        │   ├── STANDARDS_SPEC_FIRST.md                            # 四圖一表排版與白皮書標準規範
        │   ├── VIDEO_1440P_STANDARDS.md                           # 1440P 2K 影音母帶與 §3.3 幾何天條
        │   └── CORE_PITFALLS_LEDGER.md                            # 避坑血肉裝甲庫 (L2 倉庫真身記憶層)
        │
        ├── 01_頂層總綱與架構_Specs\                                # 🏛️【規格智囊抽屜 (二辦)】(白皮書、四圖一表、契約)
        │   ├── SPEC_00_Command_Governance_and_Sandbox_Matrix.md   # M260 指揮鏈治理與四沙盒矩陣白皮書
        │   ├── SPEC_01_Aria_Reverse_Engineering.md                # Aria Code 逆向解剖與 MCP 路由架構
        │   ├── SPEC_02_Neural_Appearance_Renderer.md              # PG-MOD-02 神經外觀渲染器 (四圖一表)
        │   ├── SPEC_03_Multi_GPU_Pipeline_Scheduler.md            # PG-MOD-03 多卡雙流排程調度器 (四圖一表)
        │   ├── SPEC_05_Embodied_MCP_Connector.md                  # PG-MOD-05 具身 MCP 連接器白皮書
        │   ├── SPEC_06_Edge_Sensor_Feeder.md                      # PG-MOD-06 邊緣感知資料流白皮書
        │   ├── SPEC_07_Distributed_Swarm.md                      # PG-MOD-07 分散式叢集與 DvP 白皮書
        │   ├── SPEC_08_PPM_Redundancy_Vault.md                    # PG-MOD-08 多狀態冗餘保險庫白皮書
        │   ├── SPEC_09_Teleprompter_Visualizer.md                 # PG-MOD-09 3D 視覺化與提詞串流白皮書
        │   ├── SPEC_10_System_Orchestrator.md                     # PG-MOD-10 全系統調度核心白皮書
        │   └── SPEC_13_Nexus_Master_Orchestrator.md               # PG-NEXUS-CORE 中央總裝編排器白皮書
        │
        ├── 02_基底元素庫_Level0_Elements\                          # 🛠️【Level 0 原語 (一辦)】底層微元與 Rust 微內核
        │   ├── crates\phantom_core\                               # 🦀 Rust 核心微內核
        │   │   ├── Cargo.toml                                     # cdylib/rlib 編譯宣告
        │   │   ├── src\
        │   │   │   ├── lib.rs                                     # 內核入口與符號導出
        │   │   │   ├── zdr_allocator.rs                           # ZDR 物理記憶體管理器 (0.00MB 殘留)
        │   │   │   ├── ffi.rs                                     # Zero-Copy C ABI 穿透介面
        │   │   │   └── ring_buffer.rs                             # Lock-Free 排程環
        │   │   └── tests\
        │   │       └── core_verification.rs                       # Rust 核心單元測試
        │   ├── ansi_canvas.py                                     # 終端 ANSI 畫布原語
        │   └── atomic_buffers.py                                  # 零拷貝位元組緩衝原語
        │
        ├── 03_原子小配件_Level1_Parts\                             # 🧩【Level 1 配件】單一職能配件
        │   ├── mcp_tool_adapter.py                                # MCP 轉接座
        │   ├── genesis_rom_seed.py                                # 不可逆 ROM 重生種子 (SHA-256)
        │   └── state_wal_snapshot.py                              # ASIL-D 零腦裂狀態持久化快照 (WAL)
        │
        ├── 04_功能模組庫_Level2_Modules\                           # ⚙️【Level 2 模組 (一辦/三辦)】核心業務實體代碼區
        │   ├── neural_appearance\                                 # 🎨 MOD-02: 渲染器 (runner.py + triton_kernel.py)
        │   ├── multi_gpu_scheduler\                               # ⚡ MOD-03: 多卡調度 (runner.py + gpu_pipeline_engine.py)
        │   ├── edge_perception\                                   # 🌐 MOD-06: 邊緣感知 (sensor_feeder.py)
        │   ├── swarm_consensus\                                   # ⚡ MOD-07: 拜占庭共識與 DvP 核心
        │   ├── ppm_vault\                                         # 🛡️ MOD-08: ZDR 分散式保險庫
        │   └── system_orchestrator\                               # 👑 MOD-10: 系統調度器實裝
        │
        ├── 05_中樞大腦與路由_Level3_Orchestrator\                  # 🧠【Level 3 大腦】中樞調度與海關硬門禁
        │   ├── COMMAND_CENTER_BOOTSTRAP_PAYLOAD_v256.1.md         # 📦【開機大禮包】(大腦開機必讀規約)
        │   ├── titan_orchestrator.py                              # 泰坦任務規劃中樞 (FSM 狀態機)
        │   ├── gate_before_ship_audit.py                          # Gate-Before-Ship SOP 海關雙簽硬門禁
        │   ├── nexus_master_brain.py                              # NEXUS 中央總裝調度大腦
        │   └── antigravity_bridge.py                              # 【沙盒 B】Antigravity 遠端 Linux 橋接器
        │
        ├── 06_終端控制台_Level4_CLI\                               # 🖥️【Level 4 門面】純鍵盤原生 CLI 與 TUI
        │   ├── titan_cli.py                                       # 單一入口指令 (phantom-titan)
        │   ├── terminal_ui_dashboard.py                           # 華爾街深色機構級 TUI 儀表板
        │   └── teleprompter\                                      # 即時提詞推流器與排版防禦
        │
        └── 07_混沌門禁驗收_Level5_Tests\                           # ⚡【Level 5 驗收 (三辦)】雙沙盒與 1,500 次混沌壓測
            ├── task_spec.yaml                                     # 微型工單規格書 (<= 200 Tokens)
            ├── run_test_task.py                                   # Step 4 黑盒驗收啟動器 (雙場景 100% PASS)
            ├── test_command_governance_closure.py                 # Step 3 原子級 4 大閉環測試
            ├── sandbox_a_local_ast_test.py                        # 【沙盒 A】本地進程 AST 防投毒安全檢測
            ├── sandbox_b_antigravity_e2e.py                       # 【沙盒 B】遠端 Linux 開箱驗證
            └── test_titan_chaos_e2e.py                            # 1,500 次端到端極限混沌轟炸腳本