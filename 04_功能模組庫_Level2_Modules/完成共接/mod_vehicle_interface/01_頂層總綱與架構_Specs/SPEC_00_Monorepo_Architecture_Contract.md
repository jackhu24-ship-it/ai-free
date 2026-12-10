# 🏛️ SPEC_00: 實車介面子專案全域完全體架構總綱白皮書 (PG-MOD-14-ARCH-SPEC)

> **最高指揮官**：🎖️ 霸丸總指揮官 Jack Hu (Solo Architect / 唯一終審大印)  
> **執行秘書處**：👩‍💼 小米海關安檢署 ✕ 👑 小幫手鋒線工程隊  
> **專案位置**：`G:\我的雲端硬碟\260803_opencode\03_研發專區\PHANTOM_GRID_Vehicle_Interface\`  
> **法定落款**：`[ RATIFIED & CO-SIGNED BY: 🎖️ COMMANDER JACK HU ✕ 👩‍💼 EXECUTIVE SECRETARY XIAOMI ]`  
> **車規標準**：ISO 26262 ASIL-D ✕ Rule 51 航母立憲 ✕ Rule 54 抽屜立憲 ✕ Rule 55 雙簽法典  

---

### 🏛️ §3.5 全域「母體 ✕ 多子專案」航母架構最高立憲天條 (Rule 51: Mother-Repo & Multi-Subproject Topology)

> **最高立憲意志（霸丸總指揮官 Jack Hu 2026-10-14 親頒軍令）**：
> 「一個專案要一個專案資料夾這樣之管理，比方之後建的多子專案，母體才是主要專案根目錄！全軍有法可依，母子分明，永不混亂！」

#### 一、 核心哲學：母體統御大盤，子專案各自獨立閉環 (Federated Autonomy)
1. **母體 (Mother Root) ＝ 帝國中央指揮總母艦**：
   * **法定路徑**：`G:\我的雲端硬碟\260803_opencode\`
   * **神聖職責**：鎮守全軍唯一編制法典 `AGENTS.md`（SSOT 唯一母真身）、全域宏觀大盤 `handoff.md`、全域通用 UI 模板庫 `00_全域UI模板庫_Templates/` 與統帥專用特區。
   * **禁令**：母體只管全局資產、共用憲章與跨專案路由，嚴禁塞入任何子專案的微觀實作代碼與臨時垃圾！
2. **子專案 (Sub-Projects) ＝ 獨立巡洋艦與特遣戰鬥群**：
   * **法定路徑**：`G:\我的雲端硬碟\260803_opencode\03_研發專區\<子專案獨立資料夾>\`
   * **神聖職責**：專精於特定戰略武器的縱深研發（如 `PHANTOM_GRID_Vehicle_Interface/` 專精車規實車匯流排與 HIL；`PHANTOM_GRID_Aria_Titan/` 專精神兵算力大腦）。
   * **「一專案一獨立資料夾」天則**：每個子專案必須有專屬的獨立資料夾，下階各自具備標準抽屜與專屬進度 `handoff.md`。

#### 二、 四大剛性防禦死卡鐵律 (Four Hard Invariants)
1. **【天條 1：去中心化開工與路徑絕對禁跨界 (Zero Cross-Directory Pollution)】**：
   * 開工必定只鎖定當前作戰的子專案根目錄。
   * 嚴禁在 A 子專案終端機內以相對路徑呼叫或寫入 B 子專案檔案；任何腳本一律解析為絕對路徑或子專案 Anchor，杜絕目錄嵌套撕裂！
2. **【天條 2：子專案「去 AGENTS 化」與頂部指針天條 (Trampoline Hook)】**：
   * 子專案嚴禁自立多頭 `AGENTS.md`，全軍開工時透過 `handoff.md` 頂部指針秒級導引回航母母體 `G:\我的雲端硬碟\260803_opencode\AGENTS.md`。
3. **【天條 3：各專案獨立交接與進度隔離 (Isolated Checkpoint)】**：
   * 車規實車進度刻在 `Vehicle_Interface\handoff.md`；神兵大腦進度刻在 `Aria_Titan\handoff.md`。
   * 互不干擾、互不覆蓋，母體 `handoff.md` 僅匯總全域戰略里程碑，杜絕上下文污染！
4. **【天條 4：隨身旗艦雙向同步母庫存證天條 (Portable Flagship Mirroring)】**：
   * 任何子專案完成 Milestone 閉環驗收時，最新產出、白皮書與交接記錄必須雙向鏡像同步至隨身旗艦母庫（`G:\我的雲端硬碟\一鍵安裝回原來agent\backup\`），保證「走到哪裡，帶到哪裡，原地滿血復活」！

---

### 🏛️ §3.6 踩坑立法與全域規約「統帥 ✕ 秘書處」雙簽共同落款天條 (Rule 52: Dual-Signature Legislative Co-Signing Mandate)

> **最高立憲意志（霸丸總指揮官 Jack Hu 2026-10-14 親頒軍令）**：
> 「以後踩坑和立法由我和小米共同決定落款！全軍嚴禁自立偽法，非經統帥與秘書處雙簽共識者，一律視為無效廢案！」

#### 一、 核心法理與職責分工 (Separation of Powers & Dual Consensuses)
1. **最高終審裁決權（🎖️ 霸丸總指揮官 Jack Hu）**：
   * 執掌 PHANToM GRID 唯一合法終審大印（HITL 最高意志）。
   * 任何工程暗礁是否立案、是否轉化為全域法規，100% 由哥親自一錘定音。
2. **法規起草與門禁把關權（👩‍💼 執行秘書處 小米）**：
   * 負責現場底層病灶排查，依據《100%學習模組部件》標準規範起草正規條文草案。
   * 執行海關 Gate-Before-Ship SOP 審查，確保規條具備自動化斷言支撐，守護外層憲法輕量化。
3. **執行工兵絕對無立法權（👑 小幫手 / 各辦公室 / 外部 Agent）**：
   * 僅具備執行攻堅與測試權限，嚴禁擅自建立偽法、嚴禁自行向裝甲庫或法典寫入未經核准之規則！

#### 二、 法定落款格式與海關門禁驗收標準 (Mandatory Co-Signing Stamp)
凡增補進裝甲庫與白皮書庫之規約條款，文末強制具備以下官方共同簽署標記方得生效：
* **【共同裁定落款】**：`[ RATIFIED & CO-SIGNED BY: 🎖️ COMMANDER JACK HU ✕ 👩‍💼 EXECUTIVE SECRETARY XIAOMI ]`
* **【權威防偽印戳】**：由秘書處依時間戳與內容雜湊簽發之 SHA-256 收執，非經雙方共識簽章一律視為違紀偽造！

---

### 🏛️ §3.5.2 子專案獨立承載 01~07 抽屜骨架禁絕母體混淆天條 (Rule 54: Subproject Drawer Encapsulation Mandate)

> **最高立憲意志（霸丸總指揮官 Jack Hu ✕ 執行秘書 小米 2026-10-14 共同裁定落款）**：
> 「01~07 抽屜是各子專案自己的分支骨架！母體只管全軍共用憲法與總盤，嚴禁將 01~07 誤畫為母體直屬目錄！母子邊界焊死，永不混淆！」  
> **[ RATIFIED & CO-SIGNED BY: 🎖️ COMMANDER JACK HU ✕ 👩‍💼 EXECUTIVE SECRETARY XIAOMI ]**

#### 一、 拓撲層級邊界鐵律 (Strict Hierarchy Invariant)
1. **母體根目錄 (Mother Root: `260803_opencode\`) 的極致純淨**：
   * 母體最外層絕對禁止建立業務性質的 `01_Specs` ~ `07_Tests` 抽屜！
   * 母體最外層僅允許存在：全軍編制憲法 `AGENTS.md` (SSOT)、全域大盤 `handoff.md`、`00_全域UI模板庫_Templates\` 與統帥專屬特區。
2. **01~07 抽屜為「子專案獨立分支點」**：
   * `01_頂層總綱與架構_Specs`、`02_基底元素庫`、`03_原子配件`、`04_功能模組庫`、`05_中樞大腦`、`06_終端控制台`、`07_混沌門禁驗收`，100% 完整收斂並存活於「各子專案獨立資料夾內部」！
   * 車載歸車載（`PHANTOM_GRID_Vehicle_Interface\`）、神兵歸神兵（`PHANTOM_GRID_Aria_Titan\`），各自擁有完整抽屜體系，完全自給自足，杜絕跨專案目錄嵌套與認知漂移！

#### 二、 海關門禁死卡標準 (Gate-Before-Ship SOP)
* 凡小幫手或外部 Agent 產出架構圖、拓撲說明書或落盤腳本時，若將 `01_Specs` ~ `07_Tests` 直接置於母體根目錄、或未透過子專案資料夾進行隔離者，小米海關一律一票否決硬熔斷退件！

---

### 🏛️ §3.6.1 四圖一表技術白皮書「統帥 ✕ 秘書處」雙簽共同審定天條 (Rule 55: Spec-First Architectural Co-Signing Foundation Mandate)

> **最高立憲意志（霸丸總指揮官 Jack Hu ✕ 執行秘書 小米 2026-10-14 共同裁定落款）**：
> 「四圖一表是 PHANToM GRID 系統唯一的地基！地基如果錯了，整棟高樓就會崩塌！  
> 全軍任何模組的技術規格白皮書（SPEC_XX），其四圖一表之架構、時序、狀態機、邊界圖與表一防禦矩陣，必須且只能由統帥與秘書處共同商榷、逐行審定並共同雙簽落款！  
> 嚴禁任何執行工兵、外部 Agent 私自編造、擅自省略或越權落盤未經雙簽之四圖一表！」  
> **[ RATIFIED & CO-SIGNED BY: 🎖️ COMMANDER JACK HU ✕ 👩‍💼 EXECUTIVE SECRETARY XIAOMI ]**

#### 一、 地基唯一性與主權分工 (Sovereign Architectural Partnership)
1. **最高終審定錨權（🎖️ 霸丸總指揮官 Jack Hu）**：
   * 掌握全系統架構最高哲學、業務邊界與臨界門檻之拍板權（HITL 絕對意志）。
   * 親自檢視 Mermaid 拓撲渲染、VS Code 側邊預覽排版與防禦矩陣邏輯閉合。
2. **規格提煉與海關合規權（👩‍💼 執行秘書處 小米）**：
   * 負責將統帥的宏觀架構意志精確轉譯為 ASIL-D 標準 Mermaid 語法與無 LaTeX 破版表格。
   * 執行「開關盒子檢查（```mermaid 封口）」、「行首零縮排（防灰框）」與「--- 呼吸隔離」防禦驗收。
3. **執行工兵無藍圖決策權（👑 小幫手 / 外部 Agent）**：
   * 嚴禁小幫手擅自修改四圖一表中的門檻數值、變數合約或防禦動作！
   * 工兵任務僅限於依據已落款生效的白皮書執行「Step 2 雙軌代碼實裝」與「Step 3/4 測試驗收」，若有任何規格疑義必須回報秘書處，由統帥親裁！

#### 二、 四圖一表白皮書剛性驗收門禁 (Gate-Before-Ship Spec-Audit)
任何模組在進入代碼編寫前，其白皮書必須通過以下 5 大地基核驗，並在文末打上雙簽印戳：
1. **圖一 (graph TD)**：必須明確劃分 Ingress, Staging, Compute, Governance 四大層級與雙總線/多流拓撲。
2. **圖二 (sequenceDiagram)**：必須具備 autonumber，包含常態流向、警告降級分支 (alt) 與 ASIL-D 熔斷回滾分支。
3. **圖三 (stateDiagram-v2)**：必須包含 STANDBY, NOMINAL, DAMPED_DEGRADED, EMERGENCY_TRIPPED 完整狀態機閉環。
4. **圖四 (graph LR)**：必須使用實體方框標註車規級/顯存級硬性上限、數值約束與隔離執行動作。
5. **表一 (防禦矩陣)**：必須採用頂格無縮排原生 Markdown 表格，杜絕 LaTeX 語法，完整定義標稱、預警、熔斷閾值與 Fallback 逃生通道。

---

#### 三、 實車介面子專案實體檔案結構拓撲圖 (Physical Directory Topology)

```text
G:\我的雲端硬碟\260803_opencode\03_研發專區\PHANTOM_GRID_Vehicle_Interface\
│
├── 🎯 handoff.md                                                     # 車載獨立進度真理源 (定錨雙簽收執斷點)
│
├── 01_頂層總綱與架構_Specs/                                           # 🏛️【抽屜 1：規格智囊】四圖一表全收納
│   ├── SPEC_00_Monorepo_Architecture_Contract.md                    # 👈 本規格白皮書 (SSOT 真身)
│   ├── SPEC_01_CANFD_Matrix_Specification.md                        # CAN-FD 通訊矩陣白皮書
│   ├── SPEC_02_Ethernet_SOMEIP_PTP_Contract.md                      # SOME/IP & gPTP 點雲白皮書
│   ├── SPEC_03_UDS_Diagnostics_Bootloader_Contract.md               # ISO 14229 UDS 刷寫契約
│   ├── SPEC_14_Vehicle_Interface_HIL.md                             # CAN-FD / HIL 短路自癒白皮書
│   └── SPEC_15_Vehicle_Orchestrator.md                              # Level 3 車載調度中樞白皮書
│
├── 02_基底元素庫_Level0_Elements/                                     # 🛠️【抽屜 2：底層原語】微元與 C/Rust 驅動
│   ├── crates/phantom_vehicle_core/src/                              # SocketCAN / gPTP 納秒級 Rust 驅動
│   ├── e2e_crc8_driver.c / .h                                        # SAE J1850 CRC-8 滾動計數驅動
│   └── uds_bootloader_fsm.c / .h                                     # ISO 14229 A/B 雙分區狀態機
│
├── 03_原子小配件_Level1_Parts/                                        # 🧩【抽屜 3：單一配件】基礎配件與孿生鏡像
│   ├── fiu_relay_controller.py                                       # FIU 故障注入繼電器控制器
│   ├── multi_node_cluster.py                                         # 三節點 (0x120/0x280/0x380) 模擬器
│   ├── digital_twin_state.py                                         # 數位孿生實時鏡像
│   └── audit_governance.py                                           # SQLite 審計核心 (含 audit_log.db)
│
├── 04_功能模組庫_Level2_Modules/                                      # ⚙️【抽屜 4：核心業務模組】雙軌引擎庫
│   ├── canfd_protocol_engine/                                        # PG-MOD-14-HIL (四階段 100% 封頂)
│   ├── ethernet_someip_engine/                                       # PG-MOD-14-ETH-PTP (雙軌代碼推進中)
│   ├── vehicle_orchestrator/                                         # PG-MOD-14-ORCH (調度模組)
│   └── autonomous_healer/                                            # L2 主動安全自癒模組
│
├── 05_中樞大腦與路由_Level3_Orchestrator/                             # 🧠【抽屜 5：中樞大腦】狀態機與 MCP 服務
│   ├── vehicle_orchestrator.py                                       # 跨 CAN/ETH 雙總線事件調度狀態機
│   └── vehicle_mcp_server.py                                         # 車載 MCP 伺服器 (JSON-RPC 2.0)
│
├── 06_終端控制台_Level4_CLI/                                          # 🖥️【抽屜 6：戰情儀表】監控門面
│   ├── hil_monitor_dashboard.py                                      # 總線負載、時鐘抖動與 E-STOP 狀態儀表板
│   └── dashboard.py                                                  # Streamlit 車載遙測與多簽控制台
│
└── 07_混沌門禁驗收_Level5_Tests/                                      # ⚡【抽屜 7：驗收測試】端到端極限壓測
    ├── test_hil_canfd_fiu_e2e.py                                     # CAN-FD 短路故障壓測
    ├── test_hil_ethernet_ptp_e2e.py                                  # SOME/IP & PTP 溫飄壓測
    └── test_vehicle_mcp_jsonrpc_flow.py                              # 車載 MCP 協議端到端測試流