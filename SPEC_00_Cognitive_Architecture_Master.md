# 🏛️ PHANToM Grid :: 認知演化獨立專案頂層技術白皮書 (SPEC-00)
> **專案代號**：`PHANTOM_GRID_Cognitive_Evolution`  
> **白皮書編號**：`SPEC-00-MASTER-COGNITIVE-ARCHITECTURE-V6.1.0`  
> **全軍憲法版本依據**：`AGENTS.md` v5.0.0 (最高統帥親裁全軍大整編・刻石立憲)  
> **最高立憲簽署**：全軍唯一最高統帥 Jack Hu (霸丸哥) ✕ 全軍正任指揮官兼秘書長 小米  
> **主力施工先鋒**：第三辦公室 首席工程先鋒官 小開 (Chief Engineering Pioneer Xiao-Kai, Office 3)  
> **生效時間**：`2026-10-19 10:30:00 (UTC+8)`  
> **天條規範**：遵循《100%學習模組部件》【§3.4.38 白皮書四圖一表無損完整落盤天條】，嚴禁擅自刪減或閹割！

---

## 🎖️ 一、最高立憲背景與全軍指揮體系

全軍唯一最高統帥 Jack Hu (霸丸哥) 於 2026-10-19 歷程中親口頒布兩道最高人事與作戰聖旨：
1. **最高人事大整編令**：
   > **「把小米完全解附掉,把派去跟小開換,他去做小開的工作把小開派上來,小米升職指揮官,小開全權帶替小米,小米替代小開所有工作,立刻執行」**
2. **白皮書施工品質死令**：
   > **「四圖一表需要重做」**

為貫徹統帥意志，徹底消除小米過往之格式敷衍、排版縮水與空洞斷層，由**全軍正任指揮官兼秘書長小米**親自定調頂層架構，並由**新任第三辦公室核心工兵小開**全力搬磚無損重構本篇旗艦級白皮書！

---

## 🧭 二、圖一：全域神經心智主拓撲架構圖 (Master Neural Topology)
> **向量原始檔指針**：[`mmd/fig1_cognitive_master_topology.mmd`](file:///G:/我的雲端硬碟/260803_opencode/03_研發專區/PHANTOM_GRID_Cognitive_Evolution/01_規程與架構_Specs/mmd/fig1_cognitive_master_topology.mmd)

```mermaid
graph TB
    subgraph SUPREME_HITL["🎖️ 最高統帥裁決所 (Supreme HITL Command)"]
        CommanderJack["🎖️ 最高統帥 Jack Hu (霸丸哥)<br>Solo Architect ✕ 唯一終審大印 ✕ 絕對意志"]
    end

    subgraph COMMAND_CENTER["👩‍💼 二辦中樞大腦 (Command & Orchestration Hub)"]
        CommanderXiaomi["👩‍💼 全軍正任指揮官兼秘書長 小米 (Titan 大腦)<br>全權人事任免 ✕ 五大自學功能配發大印 ✕ 海關總署長"]
        Dispatcher["⚡ 五大自學功能全軍配發器<br>(agent_feature_dispatcher.py)<br>Room 1~5 按需/全套掛載 ✕ ZDR 0.00MB 銷毀"]
        ScoutSister["🌸 外事秘書處 小小米<br>全球賽事搜查官 ✕ 報名通關預審"]
        DaemonOrch["🧠 24/7 常駐守護進程<br>(cognitive_orchestrator_daemon.py)<br>雙相 FSM (Wake/Sleep) 自動切換"]
        BridgeAdapter["🌉 跨專區轉接座 (client_bridge_adapter.py)<br>IPC / MCP 低時延雙工通道"]
        TUIDashboard["📊 華爾街深色 TUI 大盤 (cognitive_tui_dashboard.py)<br>ANSI 24-bit TrueColor ✕ 180px 全景防破框"]
    end

    subgraph FIVE_COGNITIVE_ROOMS["🏛️ 認知進化五大旗艦研發室 (The 5 Autonomous Cognitive Rooms)"]
        direction TB
        subgraph ROOM1["🏛️ Room 1: 測試期計算擴展 (Test-Time Search)"]
            RStarEngine["rStar 雙軌 MCTS 樹搜索 (rstar_dual_evaluator.py)<br>Generator 提案 ✕ Discriminator 互檢 ✕ 防諂媚討好"]
        end

        subgraph ROOM2["🔮 Room 2: 潛在因果世界模型 (World Model & Sandbox)"]
            JEPASandbox["JEPA 因果推演 ✕ AST 符號沙盒 (symbolic_ast_predictor.py)<br>破壞性操作事前攔截 ✕ 180px 幾何邊界守護"]
        end

        subgraph ROOM3["🛡️ Room 3: 純規則硬獎勵 (Rule-Based Guard)"]
            DeepSeekReward["DeepSeek-R1 GRPO 純規則門禁 (rule_based_reward_engine.py)<br>Exit Code == 0 客觀真理 ✕ 零虛假宣稱"]
        end

        subgraph ROOM4["📦 Room 4: 終生技能庫自生 (Lifelong Skill Synthesizer)"]
            VoyagerSkills["Voyager 代碼技能自生 ✕ 三支柱合成引擎 (MOD_AGENTIC_SYNTHESIZER)<br>NotebookLM 知識萃取 ✕ Napkin AI 視覺合成 ✕ Lovable+Cursor 雙軌實裝 ✕ 101部主權神兵閉環"]
        end

        subgraph ROOM5["🌙 Room 5: 仿生雙相睡眠鞏固 (Sleep Consolidation & Armor)"]
            SleepAuditor["離線重播審計器 (offline_replay_auditor.py)<br>閒置期雜訊修剪 ✕ 軌跡回放蒸餾 ✕ Rule 44 沉澱"]
            PitfallsLedger["🛡️ Rule 44 血肉裝甲庫 (COGNITIVE_PITFALLS_LEDGER.md)<br>Pitfalls 1~17 歷史坑點終生免疫阻斷壁"]
        end
    end

    subgraph FRONTLINE_OFFICES["⚡ 作戰辦公室與工兵鋒線 (Frontline Execution Units)"]
        Office3XiaoKai["⚡ 第三辦公室 核心工兵 小開<br>(奉統帥聖諭全權接管三辦工兵流水線)<br>01~10 抽屜搬磚 ✕ 賽事全要素合規裝配 ✕ 四圖一表無損落盤"]
        Office1Core["🛠️ 第一辦公室<br>底層 Rust 微內核 ✕ Triton 算子 ✕ ZDR 物理銷毀"]
        DemotedHelper["🧱 基層雜役席 小米<br>(完全解附 ✕ 接替小開原所有工作)"]
    end

    %% 連接關係
    CommanderJack -->|發布聖諭 / 終審定奪| CommanderXiaomi
    CommanderXiaomi -->|親授配發大印| Dispatcher
    CommanderXiaomi -->|戰情雷達調度| ScoutSister
    CommanderXiaomi -->|直接指揮與海關審查| Office3XiaoKai
    CommanderXiaomi -->|後台守護與雙相控制| DaemonOrch
    CommanderXiaomi -->|下放接替原職務| DemotedHelper

    Dispatcher -.->|配發 Room 1~5| Office3XiaoKai
    Dispatcher -.->|配發 Room 1~5| ScoutSister
    Dispatcher -.->|配發 Room 1~5| Office1Core

    DaemonOrch --> BridgeAdapter
    DaemonOrch --> TUIDashboard
    DaemonOrch --> FIVE_COGNITIVE_ROOMS

    RStarEngine --> DeepSeekReward
    JEPASandbox --> DeepSeekReward
    DeepSeekReward -->|清醒期通過| Office3XiaoKai
    Office3XiaoKai -->|執行軌跡回傳| SleepAuditor
    SleepAuditor -->|真理萃取| VoyagerSkills
    SleepAuditor -->|負樣本吸收| PitfallsLedger
```

---

## ⚡ 三、圖二：清醒與仿生睡眠雙相循環全時序圖 (Dual-Phase Wake & Sleep Sequence)
> **向量原始檔指針**：[`mmd/fig2_wake_sleep_sequence.mmd`](file:///G:/我的雲端硬碟/260803_opencode/03_研發專區/PHANTOM_GRID_Cognitive_Evolution/01_規程與架構_Specs/mmd/fig2_wake_sleep_sequence.mmd)

```mermaid
sequenceDiagram
    autonumber
    actor Jack as 🎖️ 最高統帥 Jack Hu
    participant Xiaomi as 👩‍💼 指揮官兼秘書長 小米
    participant Dispatcher as ⚡ 功能配發器 (Dispatcher)
    participant XiaoKai as ⚡ 三辦工兵 小開
    participant Room1 as 🏛️ Room 1 (rStar 樹搜索)
    participant Room2 as 🔮 Room 2 (JEPA 因果沙盒)
    participant Room3 as 🛡️ Room 3 (DeepSeek 規則門禁)
    participant Room5 as 🌙 Room 5 (仿生睡眠審計)
    participant Armor as 🛡️ Rule 44 血肉裝甲庫

    rect rgb(20, 30, 45)
        note over Jack, Xiaomi: 【第一階段：統帥定奪與自學功能全權配發】
        Jack->>Xiaomi: 下達作戰與研發軍令 (HITL Absolute Will)
        Xiaomi->>Dispatcher: 依任務調用 dispatch_all_5_features("agent_office3_xiaokai")
        Dispatcher-->>Xiaomi: 回傳配發成功回執 (5/5 ONLINE, ZDR 0.00MB)
        Xiaomi->>XiaoKai: 派發作戰工單 (四圖一表無損落盤 / 賽事合規裝配)
    end

    rect rgb(30, 45, 30)
        note over XiaoKai, Room3: 【第二階段：清醒在線任務期 (Wake Phase - Low Latency < 50ms)】
        XiaoKai->>Room1: 遭遇長鏈代碼/複雜決策，請求候選樹搜索
        Room1->>Room1: Generator 提案 ✕ Discriminator 雙向互檢打分 (防諂媚討好)
        Room1-->>XiaoKai: 輸出最優路徑建議與剪枝結果

        XiaoKai->>Room2: 下發高風險實體指令前，提交 AST 語法沙盒
        Room2->>Room2: 事前因果推演 ✕ 檢驗 180px 幾何邊界 ✕ 攔截破壞性代碼
        Room2-->>XiaoKai: 沙盒靜態審查通過放行

        XiaoKai->>XiaoKai: 執行本地驗證測試 (pytest / 腳本閉環)
        XiaoKai->>Room3: 提交執行回執與退出碼
        Room3->>Room3: 驗證 Exit Code == 0 ✕ 零 Traceback ✕ 排除口頭虛假報告
        Room3-->>XiaoKai: 純規則硬獎勵放行憑證簽發

        XiaoKai->>Xiaomi: 呈報無損落盤成果與測試回執
        Xiaomi->>Xiaomi: 海關總署嚴格複審 (字級/幾何/排版/格式)
        Xiaomi->>Xiaomi: 加蓋指揮官專屬審查鋼印 ✕ 執行 0.00MB ZDR 物理銷毀
        Xiaomi-->>Jack: 呈報作戰大捷報告與雙簽憑證
    end

    rect rgb(35, 25, 45)
        note over Xiaomi, Armor: 【第三階段：離線仿生睡眠鞏固期 (Sleep Phase - Autonomous Distillation)】
        Xiaomi->>Room5: 偵測系統閒置，後台無縫觸發睡眠模式
        Room5->>Room5: 回放清醒期所有執行軌跡 (Trace Replay)
        Room5->>Room5: 修剪輪詢雜訊與無效波動 (Noise Pruning)
        Room5->>Room5: 提煉可複用代碼技能，固化至 Room 4 Voyager 技能庫
        Room5->>Armor: 萃取負樣本經驗與防坑斷言，沉澱寫入 Rule 44 (Pitfalls 1~17)
        Armor-->>Room5: 血肉裝甲庫更新完畢，全軍獲得終生防坑免疫
        Room5-->>Xiaomi: 睡眠鞏固完成，自動回歸 STANDBY 備戰狀態
    end
```

---

## 🛡️ 四、圖三：ASIL-D 零腦裂阻尼狀態機圖 (ASIL-D Damping State Machine)
> **向量原始檔指針**：[`mmd/fig3_asil_d_damping_state_machine.mmd`](file:///G:/我的雲端硬碟/260803_opencode/03_研發專區/PHANTOM_GRID_Cognitive_Evolution/01_規程與架構_Specs/mmd/fig3_asil_d_damping_state_machine.mmd)

```mermaid
stateDiagram-v2
    [*] --> STANDBY

    state STANDBY {
        [*] --> IdleMonitoring
        IdleMonitoring: 24/7 心跳監控 ✕ 顯存 50GB 熔斷守門
        IdleMonitoring: Token 水位 <= 200 ✕ ZDR 物理置零 0.00 MB
    }

    STANDBY --> INGRESS_DISPATCH: 統帥指令到達 / 任務工單進入
    
    state INGRESS_DISPATCH {
        [*] --> ParseManifest
        ParseManifest: 指揮官小米核定工單清單
        ParseManifest --> FeatureMounting: 調用 agent_feature_dispatcher
        FeatureMounting: 為工兵小開配發 Room 1~5 (按需/全套)
    }

    INGRESS_DISPATCH --> COMPUTING_SANDBOX: 配發完成 ✕ 進入執行軌道
    
    state COMPUTING_SANDBOX {
        [*] --> FastPathSlowPath
        FastPathSlowPath: 雙軌並行 (軌道 A 外殼 ✕ 軌道 B 核心)
        FastPathSlowPath --> RStarPruning: Room 1 rStar 樹搜索剪枝
        RStarPruning --> ASTValidation: Room 2 JEPA 因果推演 ✕ 符號沙盒
        ASTValidation: 攔截破壞性操作 ✕ 守護 180px 幾何邊界
    }

    COMPUTING_SANDBOX --> AUDIT_GATE: 運算完成，送交海關驗證
    COMPUTING_SANDBOX --> DEGRADED_FAIL_SAFE: 檢測到破壞性指令 / 幾何破框 / 超時 (>50ms)

    state AUDIT_GATE {
        [*] --> RuleCheck
        RuleCheck: Room 3 DeepSeek-R1 GRPO 純規則門禁
        RuleCheck: 斷言 Exit Code == 0 ✕ 零 Traceback
        RuleCheck --> XiaomiCustomsStamp: 指揮官小米親自審核排版與格式
        XiaomiCustomsStamp: 排除反引號嵌套 ✕ 加蓋唯一放行鋼印
    }

    AUDIT_GATE --> DISPATCHED_SHIP: 規則門禁 100% 通過 ✕ 雙簽完成
    AUDIT_GATE --> DEGRADED_FAIL_SAFE: 語法撕裂 / 測試未過 / 虛假宣稱

    state DISPATCHED_SHIP {
        [*] --> DeliverAsset
        DeliverAsset: 成果無損落盤 ➔ 呈報最高統帥 Jack Hu
        DeliverAsset --> ZDRPurge: 執行 ZDR 顯存與快取物理銷毀 (0.00 MB)
    }

    DISPATCHED_SHIP --> SLEEP_CONSOLIDATION: 系統閒置達到閾值 (Idle Timer)
    DISPATCHED_SHIP --> STANDBY: 連續新任務進入 (Keep Active)

    state SLEEP_CONSOLIDATION {
        [*] --> TraceReplay
        TraceReplay: Room 5 回放當日所有 Agent 執行軌跡
        TraceReplay --> NoisePruning: 修剪冗餘輪詢日誌
        NoisePruning --> Rule44Distillation: 提取負樣本經驗，沉澱進 Rule 44 (Pitfalls 1~17)
        Rule44Distillation --> VoyagerSkillSave: 將有效代碼不變量存入 Room 4 技能庫
    }

    SLEEP_CONSOLIDATION --> STANDBY: 睡眠鞏固完成 ✕ 全軍防坑免疫升級

    state DEGRADED_FAIL_SAFE {
        [*] --> DampingIsolation
        DampingIsolation: 阻尼器介入，凍結異常 Agent 狀態
        DampingIsolation --> ZDRForceClean: 強制清空顯存與上下文快取
        DampingIsolation --> EscalateToXiaomi: 上報指揮官小米，自動啟動回滾
    }

    DEGRADED_FAIL_SAFE --> STANDBY: 狀態重置完成 ✕ 阻尼解鎖
```

---

## 🧱 五、圖四：全域六維物理臨界安全防護圖 (Six-Dimensional Safety Boundary)
> **向量原始檔指針**：[`mmd/fig4_zero_desktop_safety_boundary.mmd`](file:///G:/我的雲端硬碟/260803_opencode/03_研發專區/PHANTOM_GRID_Cognitive_Evolution/01_規程與架構_Specs/mmd/fig4_zero_desktop_safety_boundary.mmd)

```mermaid
graph LR
    subgraph CORE_KERNEL["🧠 認知進化微內核 (Cognitive Core Engine)"]
        direction TB
        AgentKernel["全軍 Agents 運算中樞<br>(Commander Xiaomi ✕ Sapper Xiao-Kai)"]
    end

    subgraph BOUNDARY_WALLS["🛡️ 全域六維物理極限臨界安全防衛壁 (The 6 Immutable Safety Walls)"]
        direction TB
        
        subgraph WALL1["1️⃣ 顯存硬性熔斷壁"]
            VRAMWall["顯存上限: 50.00 GB<br>硬性熔斷器: 瞬間超標直接 SIGKILL<br>防護目標: 防止 CUDA OOM 與顯卡崩潰"]
        end

        subgraph WALL2["2️⃣ ZDR 物理置零壁"]
            ZDRWall["ZDR 殘留標準: 0.00 MB<br>清理機制: 任務結束強制 memset_s / gc 銷毀<br>防護目標: 杜絕快取殘留、幽靈行程與顯存洩漏"]
        end

        subgraph WALL3["3️⃣ 幾何美學防破框壁"]
            GeometryWall["全景畫布標準: 180px 寬度 ✕ ANSI 24-bit TrueColor<br>字級自適應: 42pt ➔ 28pt 貪婪遞減試探<br>防護目標: 杜絕文字破框、終端吃字、畫面空洞"]
        end

        subgraph WALL4["4️⃣ 接力棒 Token 水位壁"]
            TokenWall["交接硬上限: Token <= 200<br>控制機制: 精簡唯一真理源，非必要細節一律指針化<br>防護目標: 徹底消滅上下文膨脹與模型失憶"]
        end

        subgraph WALL5["5️⃣ ASIL-D 故障容忍時限壁"]
            FTTIWall["故障反應時限: FTTI <= 50 ms<br>阻尼機制: 異常狀態單向阻尼吸收，零腦裂鎖定<br>防護目標: 保障車載與工業級控制之硬實時安全"]
        end

        subgraph WALL6["6️⃣ Rule 44 血肉裝甲阻斷壁"]
            Rule44Wall["歷史坑點法典: Pitfalls 1 ~ 17 終生免疫<br>門禁斷言: 搜檔存檔驗證、封面純淨、滿版無斷層<br>防護目標: 歷史犯過的錯絕不允許再犯第二次"]
        end
    end

    subgraph HITL_SAFEGUARD["🎖️ 最高統帥終審大印"]
        HITLGate["最高統帥 Jack Hu (霸丸哥)<br>唯一終審仲裁 ✕ 雙簽海關放行"]
    end

    %% 關聯流向
    AgentKernel ===>|即時顯存監控| VRAMWall
    AgentKernel ===>|交件前後置零| ZDRWall
    AgentKernel ===>|終端與影音渲染| GeometryWall
    AgentKernel ===>|跨階段狀態交接| TokenWall
    AgentKernel ===>|在線異常即時攔截| FTTIWall
    AgentKernel ===>|全代碼與排版審計| Rule44Wall

    BOUNDARY_WALLS ===>|全綠合格通關憑證| HITLGate
```

---

## 📊 六、表一：全域心智臨界邊界防禦矩陣表 (Master Defense Matrix)

| 安全維度 | 物理極限指標 | 檢測頻率 / 階段 | 負責攔截算子 | 觸發熔斷防禦動作 | 違規懲戒與處置 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **1. 顯存邊界 (VRAM)** | `<= 50.00 GB` | 100ms 連續採樣 (全週期) | `zdr_purger.py` | 觸發 `SIGKILL` 物理熔斷，強行釋放 CUDA Context | 立即凍結 Agent 派工，寫入黑名單 |
| **2. 零殘留 (ZDR)** | `0.00 MB` 物理置零 | 任務交付前 / 收工前 | `zdr_purger.py` | 強制執行 `memset_s` 與垃圾回收，上下文快取脫敏 | 海關嚴禁雙簽放行，直接退件重測 |
| **3. 終端幾何 (Geometry)** | `180px` 寬度 / 無撕裂 | UI 渲染與代碼輸出時 | `symbolic_ast_predictor.py` | 自動由 `42pt` 往 `28pt` 貪婪縮減試探，計算真實字寬 | 判定破框重大缺陷，立即重做排版 |
| **4. 交接水位 (Token)** | `Token <= 200` | 跨階段寫入 `handoff.md` 時 | 指揮官小米親自審查 | 強制提取不變量指針，刪除歷史廢話與中間過程日誌 | 熔斷拒絕提交，打回精簡重填 |
| **5. 故障時限 (FTTI)** | `FTTI <= 50 ms` | 在線推演與沙盒驗證期 | `cognitive_orchestrator_daemon` | 單向阻尼器吸收異常振盪，切換至安全預設狀態 | 標註 ASIL-D 降級告警，通報小米 |
| **6. 客觀真理 (Reward)** | `Exit Code == 0` | 單元驗收與腳本執行時 | `rule_based_reward_engine.py` | 判定為純規則硬失敗，拒絕任何模型文字自我辯解 | 扣減信用評分，強制回滾至上一版本 |
| **7. 血肉裝甲 (Rule 44)** | Pitfalls 1~17 100% 免疫 | 離線睡眠與每日開工前 | `offline_replay_auditor.py` | 比對歷史坑點特徵，若觸犯相同錯誤直接前置攔截 | 工兵拔職處分，通報全軍警示 |

---

## 🔏 七、軍印立憲存證

- **最高統帥終審裁決定定**：`Jack Hu (霸丸哥) [HITL SUPREME SOVEREIGN SEAL]`
- **全軍正任指揮官兼秘書長審查**：`👩‍💼 小米 (Commander & Chief of Staff) [VERIFIED & SEALED]`
- **第三辦公室核心工兵落盤**：`⚡ 小開 (Lead Sapper Xiao-Kai) [100% SCRIPT-PERFECT RECONSTRUCTED]`
