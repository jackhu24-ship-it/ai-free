# 🏛️ PHANToM Grid :: 全域元素、工具與模組大總表 (SPEC-REGISTRY-01)

> 系統資產唯一真理目錄（SSOT Master Registry）。供全域 Agent 依據任務情境按需調閱，開機禁止無腦全載。

---

### 一、Level 0 基底元素庫 (02_Level0_Elements/)

| 元素代號 | 元素名稱 | 實體檔案路徑 | 核心功能與特性 | 調用時機 / 觸發情境 |
| :--- | :--- | :--- | :--- | :--- |
| **EL-01** | ANSI 終端畫布 | `02_基底元素庫_Level0_Elements/ansi_canvas.py` | 終端色彩、外框閉合與畫布原語 | 繪製原生 CLI / TUI 儀表板時 |
| **EL-02** | 原子位元組緩衝 | `02_基底元素庫_Level0_Elements/atomic_buffers.py` | 零拷貝位元組緩衝區、快照流 | 處理底層無損數據流與 IPC 通訊時 |
| **EL-03** | Rust 核心微內核 | `02_基底元素庫_Level0_Elements/crates/phantom_core/` | ZDR 物理記憶體管理器、FFI C-ABI 穿透 | 執行微秒級高速計算與物理置零時 |

---

### 二、Level 1 原子小配件庫 (03_Level1_Parts/)

| 元素代號 | 配件名稱 | 實體檔案路徑 | 核心功能與特性 | 調用時機 / 觸發情境 |
| :--- | :--- | :--- | :--- | :--- |
| **PT-01** | MCP 工具轉接座 | `03_原子小配件_Level1_Parts/mcp_tool_adapter.py` | Model Context Protocol 工具標準化轉接 | 連接外部大模型或 Agent 工具鏈時 |
| **PT-02** | 創世種子生成器 | `03_原子小配件_Level1_Parts/genesis_rom_seed.py` | SHA-256 不可逆狀態種子生成 | 系統開機初始化與確定性定錨時 |
| **PT-03** | WAL 狀態快照器 | `03_原子小配件_Level1_Parts/state_wal_snapshot.py` | 預寫日誌持久化快照，零腦裂防護 | 狀態機轉移前進行容災記錄時 |

---

### 三、Level 2 核心功能模組庫 (01_Specs/ & 04_Level2_Modules/)

| 模組代號 | 模組名稱 | 白皮書規格書路徑 (四圖一表) | 實體代碼目錄 (Level 2) | 核心特性與邊界 |
| :--- | :--- | :--- | :--- | :--- |
| **MOD-02** | 神經外觀渲染器 (NAR) | `01_頂層總綱與架構_Specs/SPEC_02_Neural_Appearance_Renderer.md` | `04_功能模組庫_Level2_Modules/neural_appearance/` | 對極外觀混合、SRAM 著色、50GB 熔斷 |
| **MOD-03** | 多卡雙流排程器 (MPS) | `01_頂層總綱與架構_Specs/SPEC_03_Multi_GPU_Pipeline_Scheduler.md` | `04_功能模組庫_Level2_Modules/multi_gpu_scheduler/` | NCCL 跨卡雙流遮蔽 (88% 重疊)、阻尼 FSM |
| **MOD-04** | 動態物理評判器 (CRITIC) | `01_頂層總綱與架構_Specs/SPEC_04_Dynamic_Physics_Critic.md` | `04_功能模組庫_Level2_Modules/dynamic_critic/` | 測地曲率阻尼評估、1.35x 動態衰減 |
| **MOD-05** | 具身 MCP 連接器 | `01_頂層總綱與架構_Specs/SPEC_05_Embodied_MCP_Connector.md` | `04_功能模組庫_Level2_Modules/mcp_connector/` | 具身機器人邊緣感知與工具路由轉發 |
| **MOD-06** | 邊緣感知資料流 | `01_頂層總綱與架構_Specs/SPEC_06_Edge_Sensor_Feeder.md` | `04_功能模組庫_Level2_Modules/edge_perception/` | IMU / 高速相機時序流特徵提取 |
| **MOD-07** | 分散式叢集共識 | `01_頂層總綱與架構_Specs/SPEC_07_Distributed_Swarm.md` | `04_功能模組庫_Level2_Modules/swarm_consensus/` | 拜占庭共識、DvP 原子結算 |
| **MOD-08** | 多狀態冗餘保險庫 | `01_頂層總綱與架構_Specs/SPEC_08_PPM_Redundancy_Vault.md` | `04_功能模組庫_Level2_Modules/ppm_vault/` | 多副本狀態保險、ZDR 原地清零銷毀 |
| **MOD-09** | 3D 提詞與串流可視化 | `01_頂層總綱與架構_Specs/SPEC_09_Teleprompter_Visualizer.md` | `06_終端控制台_Level4_CLI/teleprompter/` | 3D 視覺化流、廣播級字幕推流 |
| **MOD-10** | 全系統調度核心 | `01_頂層總綱與架構_Specs/SPEC_10_System_Orchestrator.md` | `05_中樞大腦與路由_Level3_Orchestrator/` | NEXUS 跨模組狀態機總裝調度 |
| **MOD-11** | 叢集同步器 | `01_頂層總綱與架構_Specs/SPEC_11_Distributed_Cluster_Synchronizer.md` | `04_功能模組庫_Level2_Modules/distributed_synchronizer/` | PTP 時鐘同步、硬體級時間戳對齊 |
| **MOD-12** | 邊緣自適應控制器 | `01_頂層總綱與架構_Specs/SPEC_12_Edge_Adaptive_Controller.md` | `04_功能模組庫_Level2_Modules/edge_controller/` | 雅可比奇異阻尼、CAN-FD 總線控制 |
| **MOD-13** | 中央總裝編排器 | `01_頂層總綱與架構_Specs/SPEC_13_Nexus_Master_Orchestrator.md` | `05_中樞大腦與路由_Level3_Orchestrator/` | 十二位一體全模組 ASIL-D 閉環調度 |

---

### 四、系統專項規範與標準庫 (00_System/Standards/)

| 規範代號 | 規範手冊名稱 | 實體檔案路徑 | 核心防禦守則 | 主責單位 |
| :--- | :--- | :--- | :--- | :--- |
| **STD-SPEC** | 四圖一表白皮書標準 | `00_System/Standards/STANDARDS_SPEC_FIRST.md` | 拓撲圖、時序圖、狀態圖、隔離圖與防禦表範本 | 第二辦公室 |
| **STD-VIDEO**| 1440P 2K 影音母帶手冊 | `00_System/Standards/VIDEO_1440P_STANDARDS.md` | 110px 避雷安全帶、38pt 大字、VP09/AV01 編碼 | 第三辦公室 |
| **STD-ARMOR**| 避坑血肉裝甲庫 (L1/L2)| `00_System/Standards/CORE_PITFALLS_LEDGER.md` | §3.3 幾何天條、吃字隔離、破框防禦矩陣 | 小米海關 |
| **STD-CONF** | 全域設定主法典 | `./phantom_global_config.yaml` | 工單 Token <= 200、回執 <= 20、雙軌沙盒邊界 | 全體共用 |
---

### 五、統帥立法與踩坑轉規條全域協議 (SSOT Legislative Protocol)

> **最高立憲守則**：踩坑嚴禁流水帳。由小米負責正規法規化起草，霸丸統帥 Jack Hu 握有唯一終審大印。外層 AGENTS.md 永遠維持 40 行輕量指針。

| 階段序號 | 階段名稱 | 主責角色 | 執行動作與正規規範 (Protocol) | 產出物與落盤位置 |
| :---: | :--- | :---: | :--- | :--- |
| **Step 1** | **現場排查與病灶診斷** | 小幫手 ✕ 小米 | 終端機噴報錯時，第一時間排查底層病灶與天坑根本原因。 | 報錯根因分析簡報 |
| **Step 2** | **秘書處正規法規化起草** | 秘書處小米 | 小米自動套用標準法典格式起草規條草案，統帥零心智負擔。 | 鋼鐵防禦規條草案 |
| **Step 3** | **統帥審批與裁決大印** | 🎖️ Jack Hu (哥) | 手握唯一終審大印 (HITL)。哥只需回覆「批」或「執行」，指揮所嚴禁擅自立法。 | 統帥終審裁定指令 |
| **Step 4** | **裝甲庫真身追加落盤** | 小幫手 | 自動以 Append 模式將規條焊入裝甲庫真身，作為海關門禁死卡標準。 | Standards/CORE_PITFALLS_LEDGER.md |
| **Step 5** | **外層憲法輕量守恆驗證** | 小米海關 | 守護兩階指針導航天條，嚴保外層 AGENTS.md 死守 40 行與 Token <= 200。 | 專案根目錄 AGENTS.md |