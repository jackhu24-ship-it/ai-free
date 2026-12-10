# 🏛️ PHANToM Grid :: 全域元素、工具與模組大總表 (SPEC-REGISTRY-01)

> 系統資產唯一真理目錄（SSOT Master Registry）。供全域 Agent 依據任務情境按需調閱，開機禁止無腦全載。

---

### 一、Level 0 基底元素庫 (02_Level0_Elements/)

| 元素代號 | 元素名稱 | 實體檔案路徑 | 核心功能與特性 | 調用時機 / 觸發情境 |
| :--- | :--- | :--- | :--- | :--- |
| **EL-01** | ANSI 終端畫布 | `02_基底元素庫_Level0_Elements/ansi_canvas.py` | 終端色彩、外框閉合與畫布原語 | 繪製原生 CLI / TUI 儀表板時 |
| **EL-02** | 原子位元組緩衝 | `02_基底元素庫_Level0_Elements/atomic_buffers.py` | 零拷貝位元組緩衝區、快照流 | 處理底層無損數據流與 IPC 通訊時 |
| **EL-03** | Rust 核心微內核 | `02_基底元素庫_Level0_Elements/crates/phantom_core/` | ZDR 物理記憶體管理器、FFI C-ABI 穿透 | 執行微秒級高速計算與物理置零時 |
| **EL-04** | 納秒時鐘核心 | `02_基底元素庫_Level0_Elements/ptp_nanosecond_clock_core.py` | IEEE 1588v2 納秒時間戳與雙向時延計算 | 叢集 PTP 時鐘同步與精確時間測量 |
| **EL-05** | 控制指令緩衝環 | `02_基底元素庫_Level0_Elements/hal_actuator_ring_buffer.py` | 1kHz 零拷貝底盤關節控制環、前饋保持 | 執行底盤與機械臂硬體控制時 |
| **EL-06** | PPM 快照環形池 | `02_基底元素庫_Level0_Elements/ppm_ring_buffer_core.py` | 32 步靜態環形快照池、95ms 原地回滾 | 系統快照持久化與容災復原時 |
| **EL-07** | 感知環形緩衝 | `02_基底元素庫_Level0_Elements/perception_ring_buffer.py` | 零拷貝感知特徵提取環形緩衝 | 邊緣感知流多相機特徵緩存時 |

---

### 二、Level 1 原子小配件庫 (03_Level1_Parts/)

| 元素代號 | 配件名稱 | 實體檔案路徑 | 核心功能與特性 | 調用時機 / 觸發情境 |
| :--- | :--- | :--- | :--- | :--- |
| **PT-01** | MCP 工具轉接座 | `03_原子小配件_Level1_Parts/mcp_tool_adapter.py` | Model Context Protocol 工具標準化轉接 | 連接外部大模型或 Agent 工具鏈時 |
| **PT-02** | 創世種子生成器 | `03_原子小配件_Level1_Parts/genesis_rom_seed.py` | SHA-256 不可逆狀態種子生成 | 系統開機初始化與確定性定錨時 |
| **PT-03** | WAL 狀態快照器 | `03_原子小配件_Level1_Parts/state_wal_snapshot.py` | 預寫日誌持久化快照，零腦裂防護 | 狀態機轉移前進行容災記錄時 |
| **PT-04** | 卡爾曼溫飄濾波器 | `03_原子小配件_Level1_Parts/clock_drift_kalman_filter.py` | 一維卡爾曼晶振溫飄補償、剛性阻尼平滑 | 濾除時鐘網路抖動與頻率微調時 |
| **PT-05** | 雅可比 SVD 阻尼器 | `03_原子小配件_Level1_Parts/jacobian_svd_damper.py` | 雅可比條件數計算、1.35x 奇異阻尼衰減 | 運動學解算接近奇異點與防暴衝時 |
| **PT-06** | Merkle 狀態樹指紋 | `03_原子小配件_Level1_Parts/merkle_state_tree.py` | 快照狀態 Merkle 樹根雜湊與殘差度量 | 狀態一致性審計與防分叉驗證時 |
| **PT-07** | PTP 串流分流器 | `03_原子小配件_Level1_Parts/ptp_stream_demux.py` | 雙流時間戳解碼與封包分流 | 異步網路時間戳解封裝時 |

---

### 三、Level 2 核心功能模組庫 (01_Specs/ & 04_Level2_Modules/)

| 模組代號 | 模組名稱 | 白皮書規格書路徑 (四圖一表) | 實體代碼目錄 (Level 2) | 核心特性與邊界 |
| :--- | :--- | :--- | :--- | :--- |
| **MOD-00** | 指揮所工作流與沙盒 | `01_頂層總綱與架構_Specs/SPEC_00_Command_Governance_and_Sandbox_Matrix.md` | `05_中樞大腦與路由_Level3_Orchestrator/` | 工單 <=200 Token、回執 <=20 Token、雙沙盒防禦 |
| **MOD-01** | 4D 時空錨定點 (ANC) | `01_頂層總綱與架構_Specs/SPEC_01_Aria_Reverse_Engineering.md` | `04_功能模組庫_Level2_Modules/4d_spatiotemporal_anchor/` | 4D 時空流形對齊、測地曲率計算、李代數 se(3) |
| **MOD-02** | 神經外觀渲染器 (NAR) | `01_頂層總綱與架構_Specs/SPEC_02_Neural_Appearance_Renderer.md` | `04_功能模組庫_Level2_Modules/neural_appearance/` | 對極外觀混合、SRAM 著色、50GB 熔斷 |
| **MOD-03** | 多卡雙流排程器 (MPS) | `01_頂層總綱與架構_Specs/SPEC_03_Multi_GPU_Pipeline_Scheduler.md` | `04_功能模組庫_Level2_Modules/multi_gpu_scheduler/` | NCCL 跨卡雙流遮蔽 (88% 重疊)、阻尼 FSM |
| **MOD-04** | 動態物理批判器 (CRITIC) | `01_頂層總綱與架構_Specs/SPEC_04_Dynamic_Physics_Critic.md` | `04_功能模組庫_Level2_Modules/dynamic_critic/` | 測地曲率阻尼評估、1.35x 動態衰減 |
| **MOD-05** | 具身 MCP 連接器 | `01_頂層總綱與架構_Specs/SPEC_05_Embodied_MCP_Connector.md` | `04_功能模組庫_Level2_Modules/mcp_connector/` | 具身機器人邊緣感知與工具路由轉發 |
| **MOD-06** | 邊緣感知資料流 | `01_頂層總綱與架構_Specs/SPEC_06_Edge_Perception_Stream.md` | `04_功能模組庫_Level2_Modules/edge_perception_stream/` | 1,000 幀 P99 0.0045ms、50GB 熔斷、1.35x 阻尼 |
| **MOD-07** | 分散式叢集共識 (SWARM) | `01_頂層總綱與架構_Specs/SPEC_07_Cluster_Consensus_DvP.md` | `04_功能模組庫_Level2_Modules/cluster_consensus_dvp/` | 遮蔽率 88%、拜占庭防分叉、DvP 原子排程 |
| **MOD-08** | 多狀態冗餘保險庫 | `01_頂層總綱與架構_Specs/SPEC_08_PPM_Redundancy_Vault.md` | `04_功能模組庫_Level2_Modules/ppm_redundancy_vault/` | 32 步環形池、95ms 原地回滾、Nonce 防重放 |
| **MOD-09** | 3D 提詞與串流可視化 | `01_頂層總綱與架構_Specs/SPEC_09_Teleprompter_Visualizer.md` | `04_功能模組庫_Level2_Modules/teleprompter_streamer/` | Screen Estate Maxima、60 FPS 零丟幀、ZDR 覆寫 |
| **MOD-10** | 全系統調度核心 | `01_頂層總綱與架構_Specs/SPEC_10_System_Orchestrator.md` | `04_功能模組庫_Level2_Modules/system_orchestrator/` | 微秒級無鎖 IPC、看門狗毒丸熔斷 |
| **MOD-10-COG** | 雙速認知推理引擎 | `01_頂層總綱與架構_Specs/SPEC_10_Cognitive_Reasoning.md` | `04_功能模組庫_Level2_Modules/cognitive_reasoning/` | 雙速神經認知、碰撞逃逸錐、Kinematics Gate 幽靈剎車防護、1.35x 剛性阻尼、ZDR 0.00MB |
| **MOD-11** | 叢集時鐘同步器 (PTP) | `01_頂層總綱與架構_Specs/SPEC_11_Distributed_PTP_Sync.md` | `04_功能模組庫_Level2_Modules/distributed_ptp_sync/` | IEEE 1588v2、卡爾曼溫飄、1.35x Slew 阻尼 |
| **MOD-11-ACT** | 具身動作控制器 | `01_頂層總綱與架構_Specs/SPEC_11_Embodied_Action_Controller.md` | `04_功能模組庫_Level2_Modules/embodied_action_controller/` | 6-DOF 動力學、SVD 奇異點防禦、1.35x 剛性阻尼、ESTOP 抱閘、ZDR 0.00MB |
| **MOD-12** | 邊緣自適應控制器 (HAL) | `01_頂層總綱與架構_Specs/SPEC_12_Edge_Adaptive_Controller.md` | `04_功能模組庫_Level2_Modules/edge_adaptive_controller/` | 1kHz 伺服閉環、SVD 奇異阻尼、HAL_LOCKDOWN |
| **MOD-12-FUSION** | 多模態感測器融合引擎 | `01_頂層總綱與架構_Specs/SPEC_12_Sensor_Fusion.md` | `04_功能模組庫_Level2_Modules/sensor_fusion/` | 相機/光達/雷達 EKF 融合、PTP 時鐘偏差門禁、1.35x 幾何阻尼、ZDR 0.00MB |
| **MOD-13** | 中央總裝編排大腦 | `01_頂層總綱與架構_Specs/SPEC_13_Nexus_Master_Orchestrator.md` | `04_功能模組庫_Level2_Modules/nexus_master_orchestrator/` | PG-NEXUS-CORE 完全體、微秒級 E2E、全域 2-Pass ZDR (0.00MB) |
| **MOD-14** | 車規級實車介面 (HIL) | `01_頂層總綱與架構_Specs/SPEC_14_Vehicle_Interface_HIL.md` | `04_功能模組庫_Level2_Modules/canfd_protocol_engine/` | CAN-FD 矩陣、SOME/IP 乙太網、gPTP 802.1AS |
| **MOD-14-ORCH** | 車載雙總線中樞調度器 | `03_研發專區/PHANTOM_GRID_Vehicle_Interface/01_頂層總綱與架構_Specs/SPEC_15_Vehicle_Orchestrator.md` | `03_研發專區/PHANTOM_GRID_Vehicle_Interface/05_中樞大腦與路由_Level3_Orchestrator/` | 雙總線事件路由、ASIL-D 確定性狀態機、gPTP 1.25x 溫飄阻尼、50ms FTTI 熔斷、ZDR 0.00MB |
| **MOD-16-TUI** | 華爾街深色終端戰情儀表板 | `01_頂層總綱與架構_Specs/SPEC_16_Terminal_TUI_Dashboard.md` | `06_終端控制台_Level4_CLI/` | 華爾街暗夜三欄量化佈局、ANSI 24-bit TrueColor、雙緩衝無撕裂、垂直覆蓋率 >= 78%、統帥銘牌隔離帶、60 FPS 確定性刷新、ZDR 0.00MB |
| **MOD-CAD-01** | 接插件排版與縮放模組 | `02_模組專區_Level2_CommonModules/cad_modules/autocad_pinout_engine/SPEC_CAD_PINOUT_ENGINE.md` | `02_模組專區_Level2_CommonModules/cad_modules/autocad_pinout_engine/` | 空腳過濾、自適應等比縮放、AutoCAD 2021 AutoLISP 直通、4大擴充Hook |
| **MOD-CINEMA-SUPREME** | 殿堂級好萊塢電影視效擴充 | `02_模組專區_Level2_CommonModules/cinema_extension/SPEC_22_SUPREME_HOLLYWOOD.md` | `02_模組專區_Level2_CommonModules/cinema_extension/` | 4K CinemaScope 2.39:1、ACES 2.0、好采鳥 180° 防護、NCCL 雙流 85%+、1.35x 幾何阻尼、ZDR 0.00MB |
| **MOD-OMNI-HAND-01** | 全軍萬能操控之手 | `03_研發專區/PHANTOM_GRID_Omni_Hand/01_Specs/SPEC_OMNI_HAND_MASTER.md` | `03_研發專區/PHANTOM_GRID_Omni_Hand/` | L1 原生 Socket/COM、L2 FastMCP 網關、L3 無頭命令列、L4 視覺座標防破框點擊四大驅動通道、50GB 顯存硬熔斷、ZDR 物理置零 (0.00MB)、現役 26 員將士全員標配 |


---

### 四、系統專項規範與標準庫 (00_System/Standards/)

| 規範代號 | 規範手冊名稱 | 實體檔案路徑 | 核心防禦守則 | 主責單位 |
| :--- | :--- | :--- | :--- | :--- |
| **STD-SPEC** | 四圖一表白皮書標準 | `00_System/Standards/STANDARDS_SPEC_FIRST.md` | 拓撲圖、時序圖、狀態圖、隔離圖與防禦表範本 | 第二辦公室 |
| **STD-VIDEO**| 1440P 2K 影音母帶手冊 | `00_System/Standards/VIDEO_1440P_STANDARDS.md` | 110px 避雷安全帶、38pt 大字、VP09/AV01 編碼 | 第三辦公室 |
| **STD-ARMOR**| 避坑血肉裝甲庫 (L1/L2)| `00_System/Standards/CORE_PITFALLS_LEDGER.md` | §3.3 幾何天條、吃字隔離、破框防禦矩陣、RULE 56 | 小米海關 |
| **STD-CONF** | 全域設定主法典 | `./phantom_global_config.yaml` | 工單 Token <= 200、回執 <= 20、雙軌沙盒邊界 | 全體共用 |
| **SKILL-EVOLUTION** | 全域技能：模組在進化 | `.agents/skills/module-evolution/SKILL.md` | Level 2 函式庫模組一鍵升格 Level 4 CLI、1-N 數字選單、--json 回執、50GB 熔斷、ZDR 置零 | 全體共用 |
| **STD-RULE-174** | 商業 Token 統帥下令 ✕ 雙向動態切腦閉環規範 | `00_System/Standards/STD_COMMERCIAL_TOKEN_AND_BI_DIRECTIONAL_ARBITRATION.md` | 統帥下令動用商業大腦、頂層定調宣告降級免費沙盒、免費耗盡沙盒死鎖回切商業大腦破局、付費Token鎖死$0.00 | 全體共用 |
| **STD-RULE-173** | 全域賽事領域自適應風格矩陣規範 | `SPEC_01_World_Class_Dual_Brain_Architecture.md` | 統帥親傳骨架色板、5 大主題領域自適應切換 (AI/生醫/雲端/車載/金融)、1440P ACES 2.0、Knuth-Plass | 秘書長小米 |
| **ROUTER-BAT** | 4-Tier 免費水庫四維動態感知終端路由器 | `router.bat` ✕ `src/agent_router_gateway.py` | 國防隱私、顯存氣囊、幾何特徵、瀑布防塞秒級分流，付費 Token 消耗鎖死 $0.00 USD | 全體共用 |


---

### 五、雙軌沙盒安全與門禁驗收庫 (04_Modules/security_sandbox/ & 07_Tests/)

| 代號 | 組件名稱 | 實體檔案路徑 | 核心職責與邊界 | 負責兵種 |
| :--- | :--- | :--- | :--- | :--- |
| **SB-A** | 本地受限代碼沙盒 | `04_功能模組庫_Level2_Modules/security_sandbox/code_refactor_sandbox.py` | AST 防投毒、純向量回測、零全域污染 (0 Token) | 一辦 ✕ 小米 |
| **SB-A-AUDIT** | AST 語法安全審查器 | `04_功能模組庫_Level2_Modules/security_sandbox/ast_code_auditor.py` | 封殺 eval/exec/system 等破壞性系統呼叫 | 一辦 ✕ 小米 |
| **SB-B** | 雲端 Antigravity 橋接器 | `05_中樞大腦與路由_Level3_Orchestrator/antigravity_bridge.py` | 遠端容器橋接、1,500 次混沌壓測、單行 Hash 回執 | ⚡ 第三辦公室 |
| **TS-GATE-A** | 沙盒 A 本地門禁自測 | `07_混沌門禁驗收_Level5_Tests/sandbox_a_local_ast_test.py` | 驗證沙盒 A 語法防投毒與單元隔離 (EXIT_CODE: 0) | 一辦 ✕ 小米 |
| **TS-GATE-B** | 沙盒 B 雲端門禁驗收 | `07_混沌門禁驗收_Level5_Tests/sandbox_b_antigravity_e2e.py` | 驗收沙盒 B 1,500 次混沌壓測與單行憑證 | ⚡ 第三辦公室 |

---

### 五、通用單件工具模組庫 (02_模組專區_Level2_CommonModules/)

| 模組代號 | 模組名稱 | 白皮書規格書路徑 (四圖一表) | 實體代碼目錄 (Level 2) | 核心特性與邊界常數 | 調用時機 / 觸發情境 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **MOD-CAD-01** | 單插頭引腳過濾與縮放排版引擎 | `02_模組專區_Level2_CommonModules/cad_modules/autocad_pinout_engine/SPEC_CAD_PINOUT_ENGINE.md` | `02_模組專區_Level2_CommonModules/cad_modules/autocad_pinout_engine/` | 未標註空腳 100% 拋棄、0.05x 縮放鉗位、ZDR 殘留 0.00MB | **[CAD 接插件專用]** 單插頭引腳過濾、空腳剔除並縮小塞入定義表格 |
| **MOD-CAD-INSPECTOR** | AutoCAD 圖面識讀、5階工程解構與智審稽核引擎 (PG-MOD-37-INSPECTOR) | `02_模組專區_Level2_CommonModules/cad_modules/MOD_AUTOCAD_DRAWING_INSPECTOR/README.md` | `02_模組專區_Level2_CommonModules/cad_modules/MOD_AUTOCAD_DRAWING_INSPECTOR/` | 5階宏觀到微觀解構、標題欄比例、圖層分離、模型配置核對、技術備註覆蓋、球標-BOM 互鎖、ZDR 0.00MB | **[CAD 圖面識讀與智審]** 5階系統化看圖法典、工程圖審查、GD&T 公差查核與 BOM 比對 |
| **MOD-CAD-COMPONENT** | AutoCAD 零件圖塊定義、屬性管理、LISP 批次與 BOM 萃取引擎 (PG-MOD-36-COMPONENT) | `02_模組專區_Level2_CommonModules/cad_modules/MOD_AUTOCAD_COMPONENT_ENGINE/README.md` | `02_模組專區_Level2_CommonModules/cad_modules/MOD_AUTOCAD_COMPONENT_ENGINE/` | 圖塊 (BLOCK)、屬性 (ATTDEF)、LISP 批次插入 (batch_blocks.lsp)、BOM 萃取、WORM SHA-256、ZDR 0.00MB | **[CAD 零件與 BOM]** 標準零件圖塊定義、屬性管理、LISP 批次放置與 BOM 產出 |
| **MOD-CAD-ROUTING** | AutoCAD 工程級標準繪圖與精密拉線規範引擎 (PG-MOD-35-ROUTING) | `02_模組專區_Level2_CommonModules/cad_modules/MOD_AUTOCAD_ROUTING/README.md` | `02_模組專區_Level2_CommonModules/cad_modules/MOD_AUTOCAD_ROUTING/` | CNS/ISO 繪圖標準、圖層線型管理 (Continuous/Center/Hidden/Phantom)、PLINE 聚合線優先、FILLET R=0 閉合防 Gap、WORM SHA-256、ZDR 殘留 0.00MB | **[CAD 製圖拉線法典]** AutoCAD 工程製圖、拉線規範、線條幾何約束與電氣配線階層化 |
| **MOD-CAD-05** | AutoCAD 版面製作與向量出圖排版引擎 | `02_模組專區_Level2_CommonModules/cad_modules/cad_layout_production_engine/SPEC_AUTOCAD_LAYOUT_PRODUCTION_ENGINE.md` | `02_模組專區_Level2_CommonModules/cad_modules/cad_layout_production_engine/` | ASIL-D 4大出圖門禁、紙張邊界安全帶、視口鎖定 (DisplayLocked)、Defpoints 非列印隔離、PSLTSCALE=1 線型協調、ZDR 0.00MB | **[CAD 排版出圖]** AutoCAD 圖紙空間 (Layout)、頁面設定 (Page Setup)、A0~A4 標準圖框、MVIEW 比例視口、PDF 向量出圖 |
| **MOD-CAD-02** | 總成圖多點連連看與單元格排版引擎 | `02_模組專區_Level2_CommonModules/cad_modules/autocad_multipoint_harness_router/SPEC_CAD_MULTIPOINT_ROUTER.md` | `02_模組專區_Level2_CommonModules/cad_modules/autocad_multipoint_harness_router/` | 同編號正交連線、沙盒無損鏡像、居中落格、選集 2000 硬熔斷 | **[CAD 總成圖專用]** 總成圖端子連連看、相同數字自動串接並等比縮小填入小格子 |
| **MOD-CINEMA-SUPREME** | 殿堂級好萊塢電影視效工業擴充模組 | `02_模組專區_Level2_CommonModules/cinema_extension/SPEC_22_SUPREME_HOLLYWOOD.md` | `02_模組專區_Level2_CommonModules/cinema_extension/` | 4K CinemaScope 2.39:1、ACES 2.0 色彩空間、好采鳥 180° 越軸防護、多卡 NCCL 雙流遮蔽 (85%+)、1.35x 剛性幾何阻尼、OpenUSD / Live Link MCP 橋接、ZDR 0.00MB 雙程置零 | **[電影級視效]** 「好萊塢視效」、「4K院線渲染」、「電影級運鏡」、「ACES 2.0」、「好采鳥導演」 |
| **MOD-22** | 好萊塢電影級視效工業擴充模組 | `02_模組專區_Level2_CommonModules/cinema_extension/` | `02_模組專區_Level2_CommonModules/cinema_extension/` | 2.39:1 CinemaScope、OTIO/USD 軌道、ACES 2.0、50GB 熔斷、ZDR 銷毀 | **[電影級擴充/好采鳥共接]** 劇本分鏡自動拆解、好萊塢虛擬製片與高階視效管線共接調用 |
| **MOD-OMNI-HAND-01** | 萬能操控之手全域共接模組 | `02_模組專區_Level2_CommonModules/phantom_omni_hand/SPEC_OMNI_HAND.md` | `02_模組專區_Level2_CommonModules/phantom_omni_hand/` | L1 原生 / L2 MCP / L3 CLI / L4 視覺自適應降級、顯存 50GB 熔斷、ZDR 清零 0.00MB | **[全域實體軟體操控]** 操控 Maya、Blender、AutoCAD、Cinema 4K、FFmpeg、Docker、Office 及各類工業 GUI |

---

### 六、Level 4 終端控制台庫 (CLI & TUI Tooling)

| 控制台代號 | 命令名稱 / 別名 | 實體執行路徑 | 核心交互與特性 | 調用時機 / 觸發情境 |
| :--- | :--- | :--- | :--- | :--- |
| **CLI-MASTER** | `phantom` | `./phantom_cli.py` | 13 把神兵總督控制台、1-7 數字選單、零記憶負擔 | 全系統開機狀態檢視與一鍵診斷 |
| **CLI-OMNI** | `omni` | `02_模組專區_Level2_CommonModules/phantom_omni_hand/cli.py` | 萬能操控之手 CLI、4 大通道狀態、--json 回執、50GB 熔斷、ZDR 清零 | 實體軟體手動操控與 Agent 外部軟體調度 |
| **CLI-CAD-INSPECTOR** | `cad_inspector` | `02_模組專區_Level2_CommonModules/cad_modules/MOD_AUTOCAD_DRAWING_INSPECTOR/src/cli.py` | AutoCAD 圖面識讀智審 CLI、1-4 選單、--json 回執、5階門禁放行、ZDR 0.00MB | CAD 工程圖智審、標題欄檢驗、球標-BOM 比對、放行憑證 |
| **CLI-CAD-COMPONENT** | `cad_component` | `02_模組專區_Level2_CommonModules/cad_modules/MOD_AUTOCAD_COMPONENT_ENGINE/src/cli.py` | AutoCAD 零件與 BOM 萃取 CLI、1-5 選單、--csv/--json 回執、ZDR 0.00MB | CAD 零件管理、BOM 萃取產出、LISP 載入指引 |
| **CLI-CAD-ROUTING** | `cad_routing` | `02_模組專區_Level2_CommonModules/cad_modules/MOD_AUTOCAD_ROUTING/src/cli.py` | AutoCAD 精密拉線與製圖法典 CLI、1-4 數字選單、--json 回執、ASIL-D 四大防禦環、ZDR 0.00MB | CAD 工程製圖、拉線閉環檢驗、圖層預設配置、DXF 圖元生成 |
| **CLI-CAD-LAYOUT** | `cad_layout` | `02_模組專區_Level2_CommonModules/cad_modules/cad_layout_production_engine/cli.py` | AutoCAD 版面製作與出圖排版 CLI、1-N 數字選單、--json 回執、50GB 熔斷、ZDR 0.00MB | CAD 圖紙排版、視口比例鎖定、AutoLISP 生成與出圖門禁審查 |
| **CLI-PINOUT** | `pinout` | `02_模組專區_Level2_CommonModules/cad_modules/autocad_pinout_engine/cli.py` | AutoCAD 接插件排版 CLI、未標註空腳過濾、0.05x 縮放鉗位 | CAD 引腳排版無人值守終端執行 |
| **CLI-HUB** | `hub` | `src/engine/phantom_arsenal_docking_hub.py` | 全軍 27 部神兵共接總巡檢中樞、全鏈路健康探針、50GB 熔斷、ZDR 清零 | 一鍵全軍神兵共接狀態巡檢與握手探測 |


| PG-MOD-28-KICAD | kicad_hil_engine | KiCad PCB Routing & HIL Engine | 04_功能模組庫_Level2_Modules/kicad_hil_engine/ | ASIL-D |
| PG-MOD-SAMPLER-ENGINE | sampler_engine | Autonomous Edge Active Sampling & Neural Entropy Meltdown Engine | 04_功能模組庫_Level2_Modules/sampler_engine/ | ASIL-D |
| PG-MOD-TRI-BRAIN-NEXUS | tri_brain_nexus | Sovereign Tri-Brain Neural Synchronization & Holographic HUD Nexus Engine | 04_功能模組庫_Level2_Modules/tri_brain_nexus/ | IEEE 802.1AS / ASIL-D |
| **PG-MOD-47-TELEMETRY** | `telemetry_dashboard` | Zero-Touch 輕量化系統遙測與 50GB VRAM 熔斷監控看板 | `04_功能模組庫_Level2_Modules/MOD_47_TELEMETRY_DASHBOARD/` | 1,200 幀環形緩衝、50GB 熔斷、SSE/Canvas 60 FPS、ZDR 0.00MB | ASIL-D / LAW-ENG-09 |
| **PG-MOD-43-SSOT-CROSSING** | `sovereign_ssot_crossing` | 過河卒子原子同步母庫與 2-Pass ZDR (0.00MB) 物理清零門禁 | `04_功能模組庫_Level2_Modules/sovereign_ssot_crossing/` | .crossing_tmp 原子替換、排除鎖定檔、WORM SHA-256 存證、ZDR 0.00MB | ASIL-D / Rule 221 / Rule 245 |
| **PG-MOD-44-TOKEN-ROUTER** | `zero_cost_token_router` | 三階零成本優先算力瀑布路由協定 ✕ 90% 零成本主力軍 ✕ DPAPI 物理硬鎖 | `04_功能模組庫_Level2_Modules/zero_cost_token_router/` | Tier 1/2 $0 主力、Tier 3 升級硬門禁、30分鐘自動上鎖、ZDR 0.00MB | ASIL-D / Rule 243 / Rule 244 |
| **PG-MOD-45-VEHICLE-CAN-EMC** | `vehicle_can_emc_hil` | 車載 CAN-FD 64B ✕ 500k 通訊 ✕ EMC 物理在環與 50ms 硬體看門狗 | `04_功能模組庫_Level2_Modules/vehicle_can_emc_hil/` | 5,000+ fps 高吞吐、Bus-Off 自癒重置、50ms 雙向硬體看門狗、ZDR 0.00MB | ASIL-D / Rule 236 |
