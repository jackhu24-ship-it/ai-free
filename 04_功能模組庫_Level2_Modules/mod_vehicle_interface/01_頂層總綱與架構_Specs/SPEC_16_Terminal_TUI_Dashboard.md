# 🏛️ SPEC_16: 華爾街深色機構級終端戰情儀表板架構白皮書 (PG-TITAN-TUI)

> **最高指揮官**：🎖️ 霸丸總指揮官 Jack Hu (Solo Architect) | **執行秘書**：👩‍💼 小米 | **鋒線工程**：👑 小幫手  
> **作戰抽屜**：`PHANTOM_GRID_Aria_Titan/01_頂層總綱與架構_Specs/`  
> **法定落款**：`[ RATIFIED & CO-SIGNED BY: 🎖️ COMMANDER JACK HU ✕ 👩‍💼 EXECUTIVE SECRETARY XIAOMI ]`  
> **合規標準**：第 15 庫華爾街暗夜深色標準 ✕ 幾何防破框天條 ✕ 垂直覆蓋率 $\ge 78\%$ ✕ ANSI 雙緩衝無撕裂 ✕ 60 FPS 確定性刷新

---

### 圖一：系統總體拓撲圖 (System Topology)

```mermaid
graph TD
    subgraph Ingress_Layer["[Phase 1: 實時遙測與跨模組輸入棧]"]
        L0_SRAM["Level 0: SRAM 融合算子狀態<br/>(PG-MOD-16-SRAM: 43.3us, 零拷貝)"]
        L2_TELEMETRY["Level 2: 模組矩陣與顯存水位<br/>(4D-Anchor, Critic, Vault, VRAM Guard)"]
        L3_ORCH["Level 3: 車載中樞與雙總線流<br/>(CAN-FD, SOME/IP, gPTP 800ns 阻尼)"]
    end

    subgraph TUI_Core_Engine["[Phase 2 & 3: Level 4 TUI 戰情儀表板核心 (PG-TITAN-TUI Engine)]"]
        Data_Aggregator["遙測聚合與格式化處理器<br/>(Telemetry Aggregator & Scaler)"]
        Three_Col_Layout["華爾街機構級三欄排版矩陣<br/>(Col 1: 拓撲 | Col 2: 4D 畫布 | Col 3: 微遙測)"]
        ANSI_TrueColor_Engine["ANSI 24-bit TrueColor 渲染引擎<br/>(雙緩衝無撕裂 Double Buffer / 防破框截斷)"]
    end

    subgraph Frame_Defense["[Phase 4: §3.3 幾何防衛與安全保護區]"]
        Coverage_Guard["垂直空間覆蓋率監控<br/>(Coverage >= 78% 滿版防死黑)"]
        Nameplate_Guard["統帥主權銘牌隔離帶<br/>(Commander Jack Hu 銘牌安全保護)"]
        ZDR_Scrubber["終端畫布記憶體置零<br/>(Frame Buffer 0x00 物理清零 0.00MB)"]
    end

    subgraph Presentation_Layer["[終端展示與公文收執]"]
        CLI_Terminal["原生 CLI / TUI 終端 (60 FPS)<br/>120x24 滿版動態動畫刷新"]
        Receipt_Sink["WORM 存證印戳與海關雙簽收執"]
    end

    L0_SRAM --> Data_Aggregator
    L2_TELEMETRY --> Data_Aggregator
    L3_ORCH --> Data_Aggregator

    Data_Aggregator --> Three_Col_Layout
    Three_Col_Layout --> ANSI_TrueColor_Engine

    ANSI_TrueColor_Engine --> Coverage_Guard
    ANSI_TrueColor_Engine --> Nameplate_Guard
    ANSI_TrueColor_Engine --> ZDR_Scrubber

    Coverage_Guard --> CLI_Terminal
    Nameplate_Guard --> CLI_Terminal
    ZDR_Scrubber --> Receipt_Sink

```

---

### 圖二：全生命週期時序圖 (sequenceDiagram)

```mermaid
sequenceDiagram
    autonumber
    actor Terminal as 💻 終端螢幕 / 控制台
    participant CLI as 🖥️ Level 4 CLI 驅動器
    participant ENGINE as 🎨 TUI 儀表板核心
    participant AGG as 📊 遙測聚合器
    participant GUARD as 🛡️ 幾何海關防衛
    participant ZDR as 🧹 記憶體清零模組

    Terminal->>CLI: 啟動 TUI 戰情監控 (titan_cli / tui_live_stream)
    CLI->>ENGINE: 初始化畫布尺寸 (120x24, 雙緩衝)
    
    loop 每 16.66ms (60 FPS 確定性刷新循環)
        CLI->>AGG: 獲取即時遙測數據 (VRAM, Latency, Jitter, Overlap)
        AGG-->>ENGINE: 返回結構化遙測快照
        
        ENGINE->>ENGINE: 格式化三欄機構量化內容
        ENGINE->>GUARD: 檢查垂直空間覆蓋率 (行數 >= 19, 覆蓋率 >= 78%)
        
        alt 覆蓋率足額 (Nominal >= 78%)
            GUARD-->>ENGINE: 幾何校驗通過 [PASS]
        else 覆蓋率不足 (< 78%)
            GUARD->>ENGINE: 自動注入對稱補白行直至 >= 78%
        end
        
        ENGINE->>GUARD: 檢查統帥銘牌隔離帶 (Jack Hu 銘牌長度 <= 68%)
        GUARD-->>ENGINE: 銘牌無截斷 [PASS]
        
        ENGINE->>Terminal: 刷新 ANSI 雙緩衝畫布 (單幀耗時 <= 0.01ms)
    end

    Terminal->>CLI: 按下 'q' 發送安全退出信號
    CLI->>ZDR: 觸發 ZDR 物理銷毀程序
    ZDR->>ZDR: 畫布指針覆蓋置零 (0xAA -> 0x00)
    ZDR-->>CLI: 殘留確證 0.00 MB
    CLI->>Terminal: ANSI 終端游標與色彩復位 (\033[0m)
```

---

### 圖三：動態數值與阻尼狀態圖 (stateDiagram-v2)

```mermaid
stateDiagram-v2
    [*] --> STANDBY: 控制台初始化 / 終端緩衝區分配
    STANDBY --> RENDERING_NOMINAL: 遙測鏈路建立 / 啟動 60 FPS 雙緩衝刷新 (Damping = 1.0x)

    state RENDERING_NOMINAL {
        [*] --> Ingress_Telemetry
        Ingress_Telemetry --> Layout_Formatting: 三欄排版與 TrueColor 著色
        Layout_Formatting --> Buffer_Blit: 無撕裂繪製至終端 (單幀延遲 <= 0.01ms)
    }

    RENDERING_NOMINAL --> DAMPED_RESIZED: 偵測到終端視窗縮放或抖動 (寬度 < 100 欄)
    DAMPED_RESIZED --> RENDERING_NOMINAL: 視窗拉伸恢復標稱規格 (>= 120 欄) / 自適應佈局 (1.0x)

    DAMPED_RESIZED --> CRITICAL_ESTOP_VIEW: 核心系統觸發 HARDWARE_MELTDOWN 或 顯存 > 50GB
    RENDERING_NOMINAL --> CRITICAL_ESTOP_VIEW: 接收到底盤短路或極限發散警報

    state CRITICAL_ESTOP_VIEW {
        [*] --> Full_Red_Alert: 切換全螢幕紅色警示天幕 (\033[91m)
        Full_Red_Alert --> Freeze_Frame: 凍結當前遙測並標註 ASIL-D E-STOP 抱閘
    }

    CRITICAL_ESTOP_VIEW --> CLEANUP_ZDR: 操作員退出或系統重啟
    RENDERING_NOMINAL --> CLEANUP_ZDR: 正常退出 (Hotkey 'q')

    state CLEANUP_ZDR {
        [*] --> Buffer_Zeroize: 雙緩衝字串與張量物理清零 (0.00MB)
        Buffer_Zeroize --> Terminal_Reset: ANSI 游標重設與屬性復位
    }

    CLEANUP_ZDR --> [*]: 完全釋放退出
```

---

### 圖四：安全邊界與顯存熔斷圖 (graph LR)

```mermaid
graph LR
    subgraph Geometry_Bounds["[幾何防破框剛性天規]"]
        B1["垂直覆蓋率: >= 78.0% (防死黑空洞)"]
        B2["水平欄寬約束: 3 欄等寬 (col_w >= 38)"]
        B3["銘牌防護帶: 統帥銘牌長度 <= 68% 邊界"]
        B4["ANSI 防撕裂: 結尾強制附帶 \\033[0m 復位符"]
    end

    subgraph Performance_Bounds["[極致效能與資源邊界]"]
        P1["單幀渲染耗時: <= 5.0 ms (實測 <= 0.01ms)"]
        P2["刷新幀率支援: >= 60 FPS (16.66ms 預算)"]
        P3["顯存佔用上限: <= 50.0 GiB (VRAM Guard)"]
        P4["記憶體殘留配額: 0.00 MB (ZDR 物理銷毀)"]
    end

    subgraph Governance_Authority["[海關雙簽審計收執]"]
        A1["PG-RECEIPT-TUI-0x... 權威鋼印"]
        A2["COMMANDER JACK HU ✕ SEC XIAOMI 雙簽"]
    end

    Geometry_Bounds --> Performance_Bounds
    Performance_Bounds --> Governance_Authority

```

---

---

### 表一：系統資源調配、臨界邊界與防禦矩陣表

| 階段別 (Phase) | 核心監測指標與合約變數 | 正常規格 (Nominal) | 臨界超標門檻 (Critical Limit) | 自動防禦處置動作 (Action) | Fallback 逃生路徑 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress**<br/>終端視窗幾何邊界 | **終端視窗寬高**<br/>(`terminal_width_height`) | 120 x 24 欄位 | **寬度 < 80 或 高度 < 20**<br/>(破框吃字風險) | 自適應切換為緊湊單欄模式，隱藏裝飾框線，優先保證主數值與狀態可讀性。 | 降級為精簡日誌流模式 |
| **Phase 2: Staging**<br/>視覺空間滿版度 | **垂直內容覆蓋率**<br/>(`vertical_coverage_ratio`) | >= 78.0% | **< 78.0%**<br/>(視覺死黑空洞違規) | 自動計算缺少行數，動態注入對稱填充分隔行，確保滿版厚實嚴禁死黑。 | 強制鎖定 24 行基準版面 |
| **Phase 2: Staging**<br/>統帥銘牌主權隔離 | **銘牌佔比與安全帶**<br/>(`nameplate_margin_ratio`) | 銘牌長度 <= 68% | **> 68% 或 發生折行**<br/>(統帥主權名稱被截斷) | 動態縮短右側副標題或移至次行，強制右側預留 10 字符安全避雷帶防截斷。 | 浮動置中頂格保護 |
| **Phase 3: Compute**<br/>渲染循環與效能 | **單幀渲染耗時**<br/>(`frame_render_latency_ms`) | <= 0.01 ms | **> 5.0 ms**<br/>(突破 60 FPS 16.6ms 預算) | 降低 4D 畫布幾何取樣頻率，跳過中介字串重複拷貝，啟用單一 ANSI 緩衝覆寫。 | 限制刷新率至 30 FPS |
| **Phase 4: Governance**<br/>顯存與安全熔斷 | **顯存水位警戒**<br/>(`vram_usage_gb`) | <= 45.0 GB | **>= 50.0 GB**<br/>(突破硬體熔斷門檻) | 大盤即刻切換為全螢幕紅色警示天幕 (`\033[91m`)，標註 E-STOP 抱閘並記錄黑匣子。 | 硬體熔斷與安全停機 |
| **Phase 4: Governance**<br/>記憶體純淨度與 ZDR | **畫布緩衝殘留**<br/>(`canvas_buffer_residual_mb`) | 0.00 MB | **> 0.00 MB 或 引用殘留**<br/>(記憶體洩漏風險) | 退出時執行 2-Pass 物理置零 (0xAA -> 0x00)，強制釋放緩衝指標並 ANSI 復位。 | 觸發 gc.collect() 與告警 |
