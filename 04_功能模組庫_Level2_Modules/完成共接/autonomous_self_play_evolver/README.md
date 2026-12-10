# 🏛️ PHANToM GRID :: Autonomous Self-Play & RLVR Verifier Evolver (`PG-MOD-29-SELF-EVOLVE`)

> **模組代號**：`PG-MOD-29-SELF-EVOLVE` (`autonomous_self_play_evolver`)  
> **核心黑科技定位**：零人類標註左右腦自對弈出題 (Absolute Zero Self-Play) ✕ 確定性沙盒可驗證獎勵 (RLVR Deterministic Verifier) ✕ 群組相對策略優化 (GRPO Multi-Rollout Advantage) ✕ 測試期即時自演化與技能固態化引擎  
> **最高統帥**：Jack Hu (霸丸哥) ✕ **執行秘書の首席總裝**：小米 (Xiaomi)  
> **合規鋼印**：`LAW-ENG-09` (C盤沙盒隔離) ✕ `§3.4.40` (黃金三步曲) ✕ `Rule 83` (動態 `MODULE_ROOT`) ✕ `ASIL-D` (50GB 顯存硬熔斷 / ZDR `0.00MB` 雙重覆寫)

---

## 📂 標準七大黃金抽屜結構樹 (7-Drawer Sovereign Architecture Tree)

```text
autonomous_self_play_evolver/
├── README.md                                  # [根目錄] 模組中英雙語總覽、架構樹與快速點火指南
├── pyproject.toml                             # [根目錄] 現代化 Python 封裝與 CLI 入口定義檔
├── requirements.txt                           # [根目錄] 零污染純淨依賴清單 (NumPy 高速向量化核心)
├── act1_scaffold.py                           # [根目錄] 第一幕：7大標準抽屜與環境骨架一鍵點火器
├── act2_specs.py                              # [根目錄] 第二幕：四圖一表規格書與純圓括號 Mermaid 生成器
├── cli.py                                     # [控制台] Level 4 Sovereign Master CLI (1-4 傻瓜選單 & --json)
├── SKILL.md                                   # [技能書] Agent 隨插即用掛載契約與調用指南
├── docs/                                      # [抽屜 1] 頂層架構白皮書與商務提案庫
│   ├── SPEC_29_SELF_PLAY_EVOLVER.md            #   ├─ 四圖一表完整白皮書 (含內嵌 Mermaid 與防禦矩陣)
│   ├── TABLE_01_DEFENSE_MATRIX.md             #   ├─ 表一：硬體資源邊界與混沌防禦矩陣獨立母表
│   └── B2B_PURCHASE_PROPOSAL.md               #   └─ 企業級 AI 零標註自演化系統採購提案書
├── diagrams/                                  # [抽屜 2] 純圓括號 () 防呆 Mermaid 架構圖紙庫 (§3.4.41)
│   ├── 01_architecture_overview.mmd           #   ├─ 圖一：左右腦自對弈與 RLVR 驗證全局拓撲圖
│   ├── 02_execution_dataflow.mmd              #   ├─ 圖二：出題 -> 多路徑推演 -> 沙盒驗算序列圖
│   ├── 03_state_machine_safety.mmd            #   ├─ 圖三：1.35x 阻尼防發散與 50GB 顯存硬熔斷狀態機
│   ├── 04_module_interaction.mmd              #   ├─ 圖四：跨模組 (EEPROM 防坑台帳 + 技能庫) 互動圖
│   └── 05_class_hierarchy.mmd                 #   └─ 圖五：Track A / B1 / B2 核心類別繼承圖
├── src/                                       # [抽屜 3/4/5] 雙軌核心產線代碼庫 (Rule 83 動態尋址)
│   ├── runner.py                              #   ├─ [Track A] AutonomousSelfPlayRunner 頂層調度總線
│   ├── kernels/                               #   ├─ [Track B1] 微秒級 SRAM 向量算子層
│   │   └── rlvr_verifier_sram_kernel.py       #   │    └─ RLVRVerifierSRAMKernel (<= 1.85us 群組相對優勢結算)
│   └── engine/                                #   └─ [Track B2] 左右腦自對弈與沙盒驗證引擎層
│       └── self_play_evolver_engine.py        #        └─ SelfPlayEvolverEngine (Proposer x Solver x Verifier x ZDR)
├── tests/                                     # [抽屜 6] 四大原子門禁與 50/50 黑盒混沌壓測庫
│   ├── task_spec.yaml                         #   ├─ 測試期自演化任務與硬體邊界契約配置
│   ├── test_self_evolve_closure.py            #   ├─ Step 3：四大原子門禁閉環驗收腳本
│   └── run_test_task.py                       #   └─ Step 4：50/50 標稱自對弈 + 3大混沌注入壓測引擎
└── assets/                                    # [抽屜 7] WORM 不可篡改審計收執與演算法權重快照
    └── audit_receipts/                        #   └─ 存放 WORM-SELFEVOLVE-*.json 雙簽放行憑證
```

---

## ⚡ 快速點火指令 (One-Click Sovereign Ignition)

```bash
# 1. 執行 Step 3 四大原子門禁驗收 (SRAM <= 1.85us, GRPO Advantage, 50GB E-STOP, ZDR 0.00MB)
python tests/test_self_evolve_closure.py

# 2. 執行 Step 4 50/50 標稱自對弈演化 + 3 大混沌故障注入壓測
python tests/run_test_task.py

# 3. 啟動 Level 4 Sovereign CLI JSON 自動化巡檢
python cli.py --json --rounds 8 --rollouts 8
```
