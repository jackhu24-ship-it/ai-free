# PHANToM Grid 技術白皮書：teleprompter-streamer-visualizer
**模組代號**：PG-MOD-09-VIS  
**模組名稱**：展示級提詞、即時 3D 時空視覺化與廣播級推流引擎 (Teleprompter Visualizer & 3D Streamer Engine)  
**架構階層**：`04_功能模組庫_Level2_Modules/teleprompter_streamer/`  
**上游依賴**：4D 時空錨定點 (SPEC_01), 神經外觀渲染器 (SPEC_02), 泰坦中樞大腦 (SPEC_13)  
**下游介面**：華爾街終端 TUI 控制台 (SPEC_16), 外部廣播級影音管線 (OBS/NDI/WebRTC)  
**規範版本**：v2.5.0-phantom-titan  
**安全等級**：ISO 26262 ASIL-D 零抖動 / 60 FPS 零丟幀渲染  
**物理銷毀**：0.00 MB ZDR 雙程位元置零 (0xAA -> 0x00)  
**審計鋼印**：`PG-RECEIPT-VIS-0x8899FFEE3344`  
**法定落款**：[ 🎖️ COMMANDER JACK HU ✕ 👩‍💼 EXECUTIVE SECRETARY XIAOMI ]  

---

### 📁 模組實體檔案結構樹狀圖 (架構抽屜宣告)

```text
PHANTOM_GRID_Aria_Titan/
├── 01_頂層總綱與架構_Specs/
│   └── SPEC_09_Teleprompter_Visualizer.md          # [本檔案] 3D 提詞與串流視覺化四圖一表白皮書
├── 04_功能模組庫_Level2_Modules/
│   └── teleprompter_streamer/
│       ├── vis_spec.py                             # Level 2 軌道 B: 視效合約、60 FPS 門禁與防破框邊界
│       ├── vis_runner.py                           # Level 2 軌道 A: 四階段狀態機與 ZDR 雙程物理銷毀
│       ├── triton_projector.py                     # Level 2: 片上 Triton 3D 射線投射與深度緩衝
│       ├── runner.py                               # Level 2: 整合渲染調度器
│       ├── task_spec.yaml                          # 黑盒任務級規格邊界合約
│       ├── test_closure.py                         # Level 3: 單元閉環測試
│       └── run_test_task.py                        # Level 4: 黑盒雙場景驗收測試腳本
└── 07_混沌門禁驗收_Level5_Tests/
    └── test_teleprompter_e2e.py                    # Level 5: 60 FPS 極限壓測與幾何防破框驗收
```

---

### 圖一：系統總體架構與拓撲圖 (`graph TD`)

```mermaid
graph TD
    subgraph Stream_Ingress["[Phase 1: 即時串流輸入與合約檢查]"]
        Text_Stream["逐字稿 / 提示詞串流 (Teleprompter Feed)"]
        Mesh_Stream["3D 幾何特徵與時空點雲 (3D Anchor Poses)"]
        Contract_Guard["合約哨兵 (解析度 1080P / 單行 <= 28 字)"]
    end

    subgraph GPU_Render_Core["[Phase 2: 片上 60 FPS 渲染管線]"]
        VRAM_Guard["VRAM 看門狗 (軟警戒 45GB / 硬天花板 50GB)"]
        Triton_Raster["Triton 片上 3D 投射與深度光柵器"]
        Screen_Layout["Screen Estate Maxima 自適應排版引擎"]
        FPS_Sentinel["FPS 監控哨兵 (標稱 60 FPS / 臨界 50 FPS)"]
    end

    subgraph Damping_FSM["[Phase 3: 幾何防破框與動態阻尼狀態機]"]
        Anti_Overflow["防破框幾何防禦 (安全邊界內縮 110px)"]
        Damping_135["1.35x 動態幾何平滑阻尼器"]
        Frame_Drop_Gate["緊急抱閘 / 幀丟棄熔斷門禁"]
    end

    subgraph Governance_Chain["[Phase 4: 治理審計與物理置零]"]
        Broadcast_Out["1080P 60 FPS 廣播級串流輸出"]
        ZDR_Purge["ZDR 雙重覆寫 (0xAA -> 0x00) 0.00MB 殘留"]
        WORM_Receipt["WORM-VIS SHA-256 數位鋼印"]
    end

    Text_Stream --> Contract_Guard
    Mesh_Stream --> Contract_Guard
    Contract_Guard --> VRAM_Guard
    VRAM_Guard --> Triton_Raster
    Triton_Raster --> Screen_Layout
    Screen_Layout --> FPS_Sentinel
    FPS_Sentinel --> Anti_Overflow
    Anti_Overflow --> Damping_135
    Damping_135 --> Broadcast_Out
    FPS_Sentinel -->|FPS < 50| Frame_Drop_Gate
    Frame_Drop_Gate --> Broadcast_Out
    Broadcast_Out --> ZDR_Purge
    ZDR_Purge --> WORM_Receipt
```

---

### 圖二：全生命週期時序互動流向圖 (`sequenceDiagram`)

```mermaid
sequenceDiagram
    autonumber
    actor Client as 泰坦中樞大腦 (Nexus / DiT)
    participant GW as 串流閘道哨兵
    participant VRAM as 顯存看門狗 (50GB Ceiling)
    participant Engine as Triton 3D 排版引擎
    participant FPS as 幀率與幾何監控核
    participant ZDR as ZDR 物理銷毀署
    participant Audit as WORM 存證金庫

    Client->>GW: 提交視訊幀與文字提詞封包 (1080P @ 60 FPS)
    GW->>VRAM: 核驗顯存水位 (<45GB) 與單行字數 (<=28 chars)
    VRAM-->>GW: 合約校驗 PASS
    GW->>Engine: 提取預分配靜態緩衝區 (64KB 視效空間)
    Engine->>Engine: Triton 片上點雲投射與文字邊界排版
    Engine->>FPS: 提交即時影格時間戳 (Frame Budget <= 16.6ms)
    alt FPS >= 60.0 (標稱流暢)
        FPS->>Client: 1.0x 標稱輸出廣播級串流
    else 50.0 <= FPS < 60.0 (輕度抖動)
        FPS->>FPS: 啟動 1.35x 動態幾何平滑阻尼衰減
        FPS->>Client: 交付平滑降級影格
    else FPS < 50.0 或 文字溢出破框
        FPS->>FPS: 觸發 FRAME_DROP_FUSE 幀熔斷，隔離當前幀
        FPS->>Client: 復用上一安全影格快照補間
    end
    Engine->>ZDR: 觸發中介渲染緩衝區銷毀指令
    ZDR->>ZDR: 執行 0xAA -> 0x00 雙重覆寫原地置零 (0.00MB 殘留)
    ZDR->>Audit: 計算渲染輸出張量 SHA-256 雜湊
    Audit-->>Client: 簽發 PG-RECEIPT-VIS 審計收執
```

---

### 圖三：動態數值與阻尼狀態轉移圖 (`stateDiagram-v2`)

```mermaid
stateDiagram-v2
    [*] --> STANDBY: 模組就緒 / 64KB 靜態緩衝區鎖定
    STANDBY --> FRAME_INGRESS: 接收推流訊號與提詞文字
    
    state FRAME_INGRESS {
        [*] --> CheckLineLength
        CheckLineLength --> CheckVRAM: 字數 <= 28
        CheckLineLength --> FRAME_DROP_FUSE: 字數 > 32 嚴重破框
        CheckVRAM --> PASS_GATE: VRAM <= 50GB
        CheckVRAM --> FRAME_DROP_FUSE: VRAM > 50GB 顯存熔斷
    }

    FRAME_INGRESS --> FPS_RENDERING: 合約校驗通過
    
    state FPS_RENDERING {
        [*] --> TritonProject
        TritonProject --> MeasureLatency: 計算影格延遲 dt
    }

    FPS_RENDERING --> LAYOUT_SYNC: dt <= 16.6ms (FPS >= 60.0)
    FPS_RENDERING --> FPS_DAMPING: 16.6ms < dt <= 20.0ms (50 <= FPS < 60)
    FPS_RENDERING --> FRAME_DROP_FUSE: dt > 20.0ms (FPS < 50.0)

    state FPS_DAMPING {
        [*] --> ApplyDamping135: 介入 1.35x 剛性幾何平滑阻尼
    }

    state LAYOUT_SYNC {
        [*] --> ScreenEstateMaxima: 滿版抗鋸齒排印對齊
    }

    state FRAME_DROP_FUSE {
        [*] --> ReuseLastSafeFrame: 丟棄當前異常幀，凍結前幀補間
    }

    LAYOUT_SYNC --> GOVERNANCE_ZDR: 渲染完成交付輸出
    FPS_DAMPING --> GOVERNANCE_ZDR: 降級渲染交付輸出
    FRAME_DROP_FUSE --> GOVERNANCE_ZDR: 熔斷補間完成

    state GOVERNANCE_ZDR {
        [*] --> Pass1_0xAA: 填寫 0xAA 覆寫中介記憶體
        Pass1_0xAA --> Pass2_0x00: 填寫 0x00 原地物理清零
        Pass2_0x00 --> WeakrefCheck: 斷言 weakref is None (0.00MB)
        WeakrefCheck --> SignWORM: 簽署 WORM-VIS SHA-256 鋼印
    }

    GOVERNANCE_ZDR --> STANDBY: 週期完成，重置狀態機待命
```

---

### 圖四：安全邊界、顯存熔斷與幾何防護隔離圖 (`graph LR`)

```mermaid
graph LR
    subgraph Display_Envelope["[畫面排版與幾何硬邊界]"]
        D1["解析度標準: 1920x1080 (1080P 16:9)"]
        D2["影格率紅線: Target 60.0 FPS / Critical 50.0 FPS"]
        D3["文字單行標稱: <= 28 chars (安全帶 110px)"]
        D4["文字破框極限: > 32 chars (強制截斷)"]
    end

    subgraph Resource_Envelope["[系統顯存與硬體邊界]"]
        R1["軟警戒水位: 45.0 GiB (90%)"]
        R2["硬熔斷水位: 50.0 GiB (100%)"]
        R3["單幀延遲預算: <= 16.66 ms"]
    end

    subgraph Defense_Actions["[自適應防護與銷毀動作]"]
        A1["1.35x 動態幾何時間阻尼平滑"]
        A2["Frame Drop 幀丟棄與前幀安全補間"]
        A3["ZDR 雙程物理覆寫 (0xAA -> 0x00) 0.00MB"]
        A4["WORM-VIS SHA-256 數位鋼印存證"]
    end

    Display_Envelope --> Defense_Actions
    Resource_Envelope --> Defense_Actions
```

---

### 表一：系統資源調配、臨界邊界與防禦矩陣表

| 階段別 (Phase) | 核心監測指標與變數 | 標稱標準規格 (Nominal) | 臨界超標門檻 (Critical Limit) | 自動防禦處置動作 (Action) | Fallback 逃生路徑 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress** | 單行提詞字元數 (`line_chars`) | $\le 28\text{ chars}$ | $> 32\text{ chars}$ (幾何破框) | 啟動排版防溢出硬截斷，插入省略符號 | 自動換行至下一屏安全滾動槽 |
| **Phase 1: Ingress** | 顯存安全水位 (`vram_peak_gb`) | $\le 45.0\text{ GiB}$ | $> 50.0\text{ GiB}$ (顯存超標) | 拒絕渲染新輸入幀，觸發 VRAM 硬熔斷 | 凍結 3D 渲染，降級為純文字純色背景 |
| **Phase 2: Staging** | 靜態視效緩衝池 (`vis_buffer_size`) | 64 KB 零動態分配 | 偵測到額外 heap 申請 | 強制鎖定記憶體池，丟棄非法外掛 | 復用本地靜態預分配 bytearray |
| **Phase 3: Compute** | 即時推流幀率 (`stream_fps`) | $\ge 60.0\text{ FPS}$ | $50.0 \le \text{FPS} < 60.0$ | 介入 **1.35x 動態幾何平滑阻尼** | 暫時降級光線追蹤反彈次數 |
| **Phase 3: Compute** | 極限幀率熔斷 (`stream_fps_drop`) | $\ge 50.0\text{ FPS}$ | $< 50.0\text{ FPS}$ (嚴重卡頓) | 觸發 **FRAME_DROP_FUSE** 幀熔斷 | 丟棄當前幀並以上一幀安全影像置換 |
| **Phase 4: Governance**| 視效暫存記憶體殘留 (ZDR) | 0.00 MB (`ref is None`) | $> 0.00\text{ MB}$ 記憶體殘留 | 執行 0xAA->0x00 雙重覆寫強制清零 | 拋出 CRITICAL 終止進程防止洩漏 |
| **Phase 4: Governance**| 串流輸出完整性審計 | SHA-256 數位鋼印通過 | 雜湊校驗分叉或存證逾時 | 簽發安全告警並壓入 WORM 審計金庫 | 降級輸出本地 Memory Audit Hash |