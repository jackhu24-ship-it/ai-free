# PHANToM GRID - System Structure (架構拓撲與模組分層)

## 1. 六層金字塔拓撲 (Six-Layer Architecture Hierarchy)

```text
Level 5: 門禁驗收 [07_混沌門禁驗收_Level5_Tests/]
         └── 雙沙盒防禦 (沙盒 A AST 防投毒 ✕ 沙盒 B 1,500 次混沌壓測)
Level 4: 終端控制台 [06_終端控制台_Level4_CLI/]
         └── 華爾街級 TUI 儀表板、ANSI 雙緩衝無撕裂渲染 (>=78% 垂直覆蓋率)
Level 3: 中樞大腦 [05_中樞大腦與路由_Level3_Orchestrator/]
         └── Nexus 中央調度大腦、實車雙總線北向橋接器、ASIL-D 零腦裂狀態機
Level 2: 功能模組庫 [04_功能模組庫_Level2_Modules/]
         └── MOD-00 ~ MOD-14 (時空錨定、神經渲染、排程、Critic、MCP、感知、Swarm、保險庫、時鐘、控制、融合)
Level 1: 原子配件庫 [03_原子小配件_Level1_Parts/]
         └── MCP 轉接座、創世種子、WAL 快照器、卡爾曼溫飄濾波器、Merkle 狀態樹
Level 0: 基底元素庫 [02_基底元素庫_Level0_Elements/]
         └── Rust 微內核 (crates/phantom_core)、ANSI 畫布、原子緩衝區、PTP 納秒時鐘
```

## 2. 規格契約與雙軌代碼結構 (Dual-Track Pattern)
每個模組必須包含下列標準檔案結構：
- `SPEC_xx_*.md`：[Step 1] 四圖一表技術白皮書
- `*_spec.py`：[Step 2 軌道 B] 資料契約、數值常數與狀態機定義
- `*_runner.py`：[Step 2 軌道 A] 執行微內核 ✕ ZDR 物理銷毀
- `test_*_closure.py`：[Step 3] 三大工程閉環驗收 (協議數學 / 邊界安全 / ZDR 連續)
- `run_*_test_task.py`：[Step 4] 端到端黑盒壓測 (標稱壓測 / 混沌注入 / 0.00MB 終局審計)
- `task_spec.yaml`：[Step 4] 任務級黑盒邊界合約
- `__init__.py`：標準介面匯出

## 3. 全域真理總表指針 (SSOT Pointer)
- 全域大總表：`03_研發專區/PHANTOM_GRID_Aria_Titan/00_System/Standards/GLOBAL_ELEMENTS_REGISTRY.md`
- 避坑裝甲庫：`03_研發專區/PHANTOM_GRID_Aria_Titan/00_System/Standards/CORE_PITFALLS_LEDGER.md`
- 最高作戰手冊：`AGENTS.md`
- 全域主權進度交接：`handoff.md`
