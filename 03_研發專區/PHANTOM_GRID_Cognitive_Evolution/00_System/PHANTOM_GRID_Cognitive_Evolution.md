# 🏛️ PHANToM Grid :: 自主學習心智專區全域檔案結構主圖籍 (SSOT File Map)
> **專案代號**：`PHANTOM_GRID_Cognitive_Evolution`（神經認知與自主進化獨立專案）  
> **最高立憲原則**：本文件為本獨立專案檔案結構唯一真理源（Single Source of Truth）。後續任何部件、算子、修煉房或白皮書之新增與重構，必須嚴格以此結構圖為基準依據，嚴禁私自擴充或破壞階層規範。

---

## 🎖️ 一、最高權責與安裝治理

- **🎖️ 最高統帥 (HITL Supreme Sovereign)**：Jack Hu（霸丸哥 / Solo Architect）—— 握有唯一終審批准大印。
- **👩‍💼 允許安裝者 (Acting Commander)**：代理指揮官兼秘書長 小米 —— 負責全權審查驗收、單功能配發與專屬鋼印核可。
- **🌸 執行安裝者 (Executive Liaison)**：外事秘書 小小米 —— 負責全模組實體安裝、抽屜開闢、環境落地與管線對齊。

---

## 📂 二、獨立專案全域檔案結構總圖 (Full Project Architecture Tree)

**真身母體根目錄**：`G:\我的雲端硬碟\260803_opencode\03_研發專區\PHANTOM_GRID_Cognitive_Evolution\`

```text
G:\我的雲端硬碟\260803_opencode/
└── 03_研發專區/
    └── PHANTOM_GRID_Cognitive_Evolution/            # ★【自主學習與演化獨立研發專案真身】★
        │
        ├── phantom_cognitive_config.yaml            # [專案主法典] 24/7 守護進程、雙速排程、MCTS 算力、睡眠參數
        ├── README.md                                # 專案總綱：1.0~3.0 歷史傳承與 4.0 全天候自學路線圖
        │
        ├── 00_System/                               # [專案法典與避坑標準庫]
        │   ├── PHANTOM_GRID_Cognitive_Evolution.md  # 【★本檔：全域檔案結構圖與部件新增依據規範★】
        │   ├── Standards/
        │   │   ├── STANDARDS_COGNITIVE_SPEC.md      # 四圖一表施工規範標準
        │   │   └── COGNITIVE_PITFALLS_LEDGER.md     # 【原 pitfalls.md】Rule 44 血肉裝甲庫 (1~17 坑點完整保留並擴充)
        │   └── Docs/
        │       ├── AUTONOMOUS_STATUTES_V1_V4.md     # 【原 1_2_3_STATUTES】自主學習 1.0~4.0 演化全景法典
        │       └── RESEARCH_GLOBAL_AI_FRONTIERS.md  # 全球前沿調研總綱 (NeurIPS/ICLR/DeepSeek-R1/rStar/JEPA)
        │
        ├── 01_頂層總綱與架構_Specs/                 # [一級模組規格白皮書 (Spec-First 先行)]
        │   │
        │   ├── mmd/                                 # ★★★【MMD 原始施工圖紙抽屜 (Mermaid Blueprints)】★★★
        │   │   ├── fig1_cognitive_master_topology.mmd     # [總綱] 4.0 全域心智神經拓撲架構圖
        │   │   ├── fig2_wake_sleep_sequence.mmd          # [總綱] 清醒任務期 ➔ 離線睡眠期時序圖
        │   │   ├── fig3_asil_d_damping_state_machine.mmd  # [總綱] ASIL-D 零腦裂心智阻尼狀態機
        │   │   ├── fig4_zero_desktop_safety_boundary.mmd  # [總綱] 幾何防破框與 50GB 顯存防禦隔離圖
        │   │   ├── fig1_rstar_mcts_search_tree.mmd        # [Room 1] rStar 雙模型互檢樹搜索拓撲
        │   │   ├── fig2_vine_ppo_credit_assignment.mmd    # [Room 1] VinePPO 步級蒙特卡洛時序圖
        │   │   ├── fig1_jepa_latent_world_model.mmd       # [Room 2] Yann LeCun JEPA 隱空間推演拓撲
        │   │   ├── fig4_ast_symbolic_sandbox_boundary.mmd # [Room 2] AST 符號沙盒 What-If 防禦圖
        │   │   ├── fig3_deepseek_rule_reward_gate.mmd     # [Room 3] Exit Code 0/1 純規則硬門禁狀態機
        │   │   ├── fig1_memgpt_amem_memory_graph.mmd      # [Room 4] A-MEM 卡片盒雙向拓撲鏈接圖
        │   │   ├── fig2_sleep_consolidation_pipeline.mmd  # [Room 5] 仿生睡眠噪聲修剪與真理蒸餾時序
        │   │   ├── fig1_voyager_skill_library_flow.mmd    # [Room 6] Voyager 代碼技能自生與提煉流程
        │   │   └── fig3_vstar_dpo_immunity_flywheel.mmd   # [Room 7] V-STaR 負樣本自舉 DPO 免疫狀態機
        │   │
        │   ├── SPEC_00_Cognitive_Architecture_Master.md # [總綱] 全域心智架構拓撲、雙相睡眠時序與狀態機白皮書
        │   ├── SPEC_10_Cognitive_Reasoning_Legacy.md# 【原 MOD-10】雙速神經認知推理白皮書 (完全繼承)
        │   ├── SPEC_01_Test_Time_Search_Engine.md   # [SPEC-01] rStar 雙模型互檢 MCTS 與 VinePPO 步級信用分配
        │   ├── SPEC_02_Latent_World_Model.md        # [SPEC-02] JEPA 潛在因果世界模型與 AST 符號沙盒
        │   ├── SPEC_03_Rule_Based_Reward_Guard.md   # [SPEC-03] DeepSeek-R1 GRPO 純規則硬獎勵與防作弊門禁
        │   ├── SPEC_04_Hierarchical_Memory_AMEM.md  # [SPEC-04] MemGPT 階層分頁 (<=200 Tokens) 與 A-MEM 卡片盒
        │   ├── SPEC_05_Bionic_Sleep_Consolidation.md# [SPEC-05] 仿生雙重學習 (CLS) 離線重放與真理蒸餾
        │   ├── SPEC_06_Voyager_Skill_Synthesizer.md # [SPEC-06] Voyager 級代碼技能自生庫與防坑裝甲提煉
        │   └── SPEC_07_VSTaR_Collective_DPO.md      # [SPEC-07] V-STaR 負樣本自舉與 Task Arithmetic 權重合併
        │
        ├── 02_基底元素庫_Level0_Elements/           # [Level 0 基底元素 (底層原子緩衝與高速微內核)]
        │   ├── __init__.py
        │   ├── atomic_token_buffer.py               # 零拷貝 Token 環形緩衝區與快照機制
        │   ├── zdr_memory_scrubber.py               # ZDR 物理記憶體 0.00MB 銷毀與熔斷器
        │   └── crates/
        │       └── cognitive_rust_core/             # Rust 高速微內核 (用於 MCTS 萬次高速 Rollout 剪枝)
        │           ├── Cargo.toml
        │           └── src/lib.rs
        │
        ├── 03_原子小配件_Level1_Parts/               # [Level 1 原子配件 (通用微算子)]
        │   ├── __init__.py
        │   ├── ast_code_analyzer.py                 # AST 語法樹靜態分析與依賴提取器
        │   ├── wcwidth_geometric_calibrator.py      # 字符真實寬度與 180px 幾何邊界微探測器
        │   ├── exit_code_oracle.py                  # 終端 Exit Code 0/1 判定原語
        │   └── token_watermark_sensor.py            # 上下文水位感測器 (200 Token 硬邊界預警)
        │
        ├── 04_功能模組庫_Level2_Modules/            # [Level 2 核心功能模組 (新舊融合七大演化修煉房)]
        │   ├── __init__.py
        │   ├── 01_search_engine/                    # 【第一房：MCTS 樹搜索】(thought_mcts_scheduler / rStar / VinePPO)
        │   ├── 02_world_model/                      # 【第二房：潛在因果世界模型】(latent_world_model / JEPA / AST 沙盒)
        │   ├── 03_reward_guard/                     # 【第三房：純規則硬獎勵】(DeepSeek-R1 GRPO / Exit Code / 防作弊)
        │   ├── 04_cognitive_memory/                 # 【第四房：階層認知記憶】(working_memory_pager / A-MEM 卡片盒)
        │   ├── 05_sleep_consolidation/              # 【第五房：仿生睡眠記憶鞏固】(offline_replay / 噪聲修剪 / 真理蒸餾)
        │   ├── 06_skill_synthesizer/                # 【第六房：Voyager 代碼技能自生庫】(auto_armor / dynamic_skills_vault)
        │   └── 07_collective_dpo/                   # 【第七房：DPO 經驗飛輪】(dpo_flywheel / task_arithmetic / V-STaR)
        │
        ├── 05_中樞大腦與路由_Level3_Orchestrator/   # [Level 3 中樞大腦 (24/7 守護中樞)]
        │   ├── __init__.py
        │   ├── cognitive_dual_speed_runner.py       # 【原 cognitive_runner.py 升級版】
        │   ├── cognitive_orchestrator_daemon.py     # 24/7 後台守護進程 (在線/睡眠雙相自動切換)
        │   ├── wake_sleep_state_machine.py          # ASIL-D 零腦裂雙相狀態機 (WAKE -> SLEEP -> DISTILL -> WAKE)
        │   └── client_bridge_adapter.py             # 向全艦各專區與幾米平台輸出認知服務之 IPC/MCP 轉接座
        │
        ├── 06_終端控制台_Level4_CLI/                 # [Level 4 CLI (心智儀表板與狀態大盤)]
        │   ├── __init__.py
        │   ├── cognitive_tui_dashboard.py           # 華爾街深色 TUI 心智大盤 (顯示 MCTS 深度、記憶水位、睡眠進度)
        │   └── evolution_cli.py                     # 命令列控制工具 (手動觸發睡眠鞏固、檢視技能庫)
        │
        └── 07_混沌門禁驗收_Level5_Tests/            # [Level 5 混沌門禁驗收 (Gate-Before-Ship)]
            ├── __init__.py
            ├── test_cognitive_closure_v1_v4.py      # 【原 test_closure.py ✕ test_self_learning 合體版】
            ├── test_mcts_closure.py                 # MCTS 樹搜索剪枝閉環測試
            ├── test_latent_world_model.py           # 因果預測與幾何邊界測試
            ├── test_sleep_distillation_closure.py   # 睡眠重放與真理蒸餾閉環
            ├── test_zdr_zero_residual.py            # ZDR 記憶體物理 0.00MB 殘留測試
            └── test_1500_chaos_endurance.py         # 1,500 次混沌壓測與 SHA-256 雙簽門禁
```

---

## 🛠️ 三、後續新增部件之標準準則 (Engineering Evolution Rules)

未來任何 Agent、工程師或修煉房演化產生新部件時，強制遵循以下 **五階定位天條**：

1. **若為規格圖紙**：
   - 原始向量圖紙一律落盤於 `01_Specs/mmd/fig*.mmd`。
   - 技術白皮書一律落盤於 `01_Specs/SPEC_*.md`，並強制具備「四圖一表無損完整落盤」。
2. **若為底層極限運算 / C-ABI / Rust 模組**：
   - 一律歸入 `02_基底元素庫_Level0_Elements/`，並執行 1.0ms 延遲與 ZDR 0.00MB 物理清零。
3. **若為通用微算子 / 感測器 / 檢查器**：
   - 一律歸入 `03_原子小配件_Level1_Parts/`，單檔行數控制在 200 行以內，維持極簡原子性。
4. **若為全新演化修煉房 / 演算法核心**：
   - 一律歸入 `04_功能模組庫_Level2_Modules/`，依照功能命名獨立子目錄，並嚴禁跨目錄隱含依賴。
5. **若為中樞排程 / 守護進程 / 跨專區轉接座**：
   - 一律歸入 `05_中樞大腦與路由_Level3_Orchestrator/`，貫徹 ASIL-D 零腦裂狀態機。
6. **所有新增代碼**：
   - 必須於 `07_Tests/` 新增對應的閉環測試檔案，並通過本地沙盒驗證與海關雙簽放行！
