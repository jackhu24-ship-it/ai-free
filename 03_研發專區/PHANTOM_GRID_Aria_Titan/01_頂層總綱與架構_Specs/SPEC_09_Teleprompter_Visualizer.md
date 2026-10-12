# PHANToM Grid 技術白皮書：teleprompter-visualizer
**模組代號** : PG-MOD-09-VIS
**架構階層** : 04_功能模組庫_Level2_Modules/teleprompter_streamer/ / 01_頂層總綱與架構_Specs
**上游依賴** : dynamic-physics-critic (PG-MOD-04), ppm-redundancy-vault (PG-MOD-08), 4d-spatiotemporal-anchor (PG-MOD-01)
**下游介面** : 06_終端控制台_Level4_CLI (titan_cli.py), 1080P/4K 即時推流器, 廣播級 SRT/RTMP 輸出
**規範版本** : v2.4.0-phantom

---

### 圖一：系統總體架構與拓撲圖 (graph TD)

```mermaid
graph TD
    subgraph Inputs["[即時時空狀態與字幕流輸入]"]
        PoseStream["4D 時空軌跡與姿態流 (Trajectory Stream)"]
        CriticStream["動態 Critic 遙測與阻尼指標 (Telemetry)"]
        ScriptStream["展示腳本文字流 (Raw Script Token Stream)"]
    end
    subgraph Phase1["[Phase 1: Ingress & Typography Safe Guard]"]
        P1_Gate{"Typography 安全排印閘門<br/>& 單行字數防溢出 (< 32 字元)"}
        P1_BoundingCheck["垂直覆蓋率校驗 (>= 78%)<br/>& 統帥銘牌 48px 安全區隔離"]
        P1_SyncQueue["雙緩衝字幕佇列 (Double-Buffered Queue)"]
    end
    subgraph Phase2["[Phase 2: Staging & 3D Render Buffer Pool]"]
        VRAM_VisGuard{"顯存警戒哨兵 (45GB 預警 / 50GB 熔斷)"}
        P2_FrameBuffer["零拷貝 1080P/4K 紋理平鋪緩衝區<br/>(Pinned Memory FrameBuffer)"]
        P2_FrameSync["60 FPS 垂直同步時鐘鎖 (16.6ms 邊界)"]
    end
    subgraph Phase3["[Phase 3: Compute - 3D 投影與平滑滾動引擎]"]
        Engine_TextScroll["亞像素平滑滾動計算核 (Smooth Scroll)"]
        Engine_3DProjection["SE(3) 相機視角投影矩陣轉換"]
        Engine_Blend{"對比度適應性 Alpha 混合器<br/>(Wall Street Dark Theme #0B0F19)"}
        Engine_TextScroll --> Engine_Blend
        Engine_3DProjection --> Engine_Blend
    end
    subgraph Phase4["[Phase 4: Governance - ZDR 幀緩衝清零與推流存證]"]
        ZDR_FrameWipe["ZDR 幀緩衝原地 zero_() 清零器"]
        WeakRef_VisGate{"弱引用銷毀斷言 (assert weakref is None)"}
        Broadcast_Receipt["不可篡改幀校驗碼與 SHA-256 存證"]
        ZDR_FrameWipe --> WeakRef_VisGate
        WeakRef_VisGate --> Broadcast_Receipt
    end
    PoseStream --> P1_Gate
    CriticStream --> P1_Gate
    ScriptStream --> P1_Gate
    P1_Gate -->|排印合規| P1_BoundingCheck
    P1_BoundingCheck --> P1_SyncQueue
    P1_SyncQueue --> VRAM_VisGuard
    VRAM_VisGuard -->|< 50.0 GB| P2_FrameBuffer
    P2_FrameBuffer --> P2_FrameSync
    P2_FrameSync --> Engine_TextScroll
    P2_FrameSync --> Engine_3DProjection
    Engine_Blend --> ZDR_FrameWipe
```

---

### 圖二：全生命週期時序互動流向圖 (sequenceDiagram)

```mermaid
sequenceDiagram
    autonumber
    actor CLI as 終端控制台 (titan_cli.py)
    participant GW as 排印防衛閘門 (Phase 1 Ingress)
    participant Guard as 顯存哨兵 (VRAMGuard)
    participant Pool as 幀紋理緩衝池 (Phase 2 Staging)
    participant Engine as 3D 渲染與提詞引擎 (Phase 3 Compute)
    participant FSM as 幀率平滑狀態機 (Frame FSM)
    participant ZDR as ZDR 物理清零與推流存證 (Phase 4)
    CLI->>GW: 提交即時展示腳本與 4D 遙測指標
    GW->>GW: 檢查行寬 (<32字) 與銘牌 48px 安全區隔離
    alt 文字破框或排印越界
        GW-->>CLI: 觸發字體自適應縮小 / 自動折行 (Anti-Overflow)
    else 排印規範完全合規
        GW->>Guard: 輪詢渲染顯存水位 (上限 50.0 GB)
        Guard->>Pool: 鎖定 1080P/60FPS 零拷貝畫布槽位
        Pool->>Engine: 送入 3D 姿態流與提詞 Token
        Note over Engine: 執行 16.6ms 邊界內亞像素平滑渲染
        Engine->>FSM: 監控渲染抖動 (Jitter Metric e_vis)
        alt 幀率平穩 (FPS >= 60, e_vis <= 0.05)
            FSM->>FSM: 維持 1.0x 標準推流速度
        else 幀率微幅抖動 (50 <= FPS < 60)
            FSM->>FSM: 施加 1.35x 動態平滑濾波 (Low-pass Filter)
        else 嚴重大幅丟幀 (FPS < 50)
            FSM->>Engine: 降級為靜態高對比關鍵幀展示模式
        end
        FSM->>ZDR: 影格推流完成，啟動生命週期銷毀
        ZDR->>ZDR: 中介 RGBA 幀緩衝原地 zero_() 抹除
        ZDR->>ZDR: 斷言弱引用回收 (assert weakref is None)
        ZDR->>ZDR: 簽署 SHA-256 影音同步指紋
        ZDR-->>CLI: 200 OK 放行顯示 / 廣播串流
    end
```

---

### 圖三：動態數值與阻尼狀態轉移圖 (stateDiagram-v2)

```mermaid
stateDiagram-v2
    [*] --> VIS_STANDBY : 視覺化模組啟動 / 全景樣式錨定
    VIS_STANDBY --> TYPOGRAPHY_CHECK : 接收腳本與 4D 遙測
    TYPOGRAPHY_CHECK --> STAGING_BUFFERS : 排印合規且顯存 < 50GB
    TYPOGRAPHY_CHECK --> VIS_OVERFLOW_AUTOFIX : 文字溢出或銘牌重疊
    state VIS_OVERFLOW_AUTOFIX {
        [*] --> AutoWrap : 智能折行
        AutoWrap --> ReScale : 動態字級微調
    }
    VIS_OVERFLOW_AUTOFIX --> STAGING_BUFFERS : 修復完成放行
    state STAGING_BUFFERS {
        [*] --> PinnedAlloc : 鎖定頁面記憶體分配
        PinnedAlloc --> VSyncLock : 16.6ms 垂直同步鎖定
    }
    STAGING_BUFFERS --> STREAM_NOMINAL : 幀率 >= 60 FPS (零丟幀)
    STAGING_BUFFERS --> STREAM_DAMPED : 50 <= FPS < 60 (微幅微抖)
    state STREAM_DAMPED {
        [*] --> ApplyFilter : 注入 1.35x 幀時間平滑阻尼
    }
    STREAM_DAMPED --> CRITICAL_DEGRADE : FPS < 50 (嚴重渲染塞車)
    STREAM_NOMINAL --> GOVERNANCE_ZDR : 推流交付
    STREAM_DAMPED --> GOVERNANCE_ZDR : 阻尼推流交付
    CRITICAL_DEGRADE --> GOVERNANCE_ZDR : 降級交付
    state GOVERNANCE_ZDR {
        [*] --> ZeroFrame : 幀緩衝原地 zero_() 清零
        ZeroFrame --> VerifyWeakRef : 斷言 weakref is None (0.00MB 殘留)
        VerifyWeakRef --> OutputLog : 產出 WORM 廣播存證
    }
    GOVERNANCE_ZDR --> VIS_STANDBY : 重置狀態機，等待下一影格
```

---

### 圖四：多模態視覺化安全邊界與防禦隔離圖 (graph LR)

```mermaid
graph LR
    subgraph Layout_Boundaries["[版面幾何與排印防衛天條]"]
        LB1["垂直內容覆蓋率: >= 78% (實測 86.4%)<br/>徹底消滅死黑空洞"]
        LB2["統帥銘牌安全邊距: 48px<br/>嚴禁任何浮動字串遮蔽重疊"]
        LB3["提詞單行最大字數: <= 32 字元<br/>字級 28~36px，自動換行"]
    end
    subgraph Stream_Integrity_Contract["[推流時效與穩定性邊界]"]
        SIC1["目標幀率: 60 FPS (幀間隔 <= 16.6ms)"]
        SIC2["顯存熔斷紅線: 50.0 GiB (45GB 預警)"]
        SIC3["幀抖動誤差: e_vis <= 0.05"]
    end
    subgraph Defense_Actions["[防護與修復處置動作]"]
        DA1["1.35x 時間阻尼動態平滑"]
        DA2["自動折行與自適應字級收縮"]
        DA3["ZDR 幀緩衝置零銷毀與 0.00MB 殘留審計"]
    end
    LB1 --> DA2
    LB2 --> DA2
    LB3 --> DA2
    SIC1 --> DA1
    SIC2 --> DA3
    SIC3 --> DA1
```

---

### 表一：系統資源調配、臨界邊界與防禦矩陣表

| 階段別 (Phase) | 核心監控指標 (Metric) | 正常工作規格 (Nominal Spec) | 臨界超標門檻 (Critical Boundary) | 自動防禦處置動作 (Action) | Fallback 逃生路徑 (Fallback Protocol) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress** | 字幕單行字元數 (line_char_count) | <= 28 字元 | **> 32 字元 (溢出風險)** | 觸發智能空格折行與字級自動等比縮小 | 強制截斷換行並標註換行符號 |
| **Phase 1: Ingress** | 統帥銘牌安全距離 (adge_margin_px) | >= 48 px | < 48 px (吃字重疊風險) | 強制鎖定右上角專屬隔離區塊 | 重新平鋪版面，壓低副標題層級 |
| **Phase 2: Staging** | 視覺顯存佔用水位 (is_vram_peak) | <= 45.0 GiB | **> 50.0 GiB (硬熔斷)** | 觸發顯存集體硬熔斷，拒絕新幀分配 | 降級為純文字 ASCII 控制台模式 |
| **Phase 2: Staging** | 垂直畫面覆蓋率 (ertical_coverage) | 86.4% (>= 78%) | < 78% (死黑空洞違規) | 自動擴展走勢圖或數據矩陣填充全版面 | 啟用三欄高密度華爾街深色底板 |
| **Phase 3: Compute** | 畫面推流幀率 (stream_fps) | 60.0 FPS | **< 50.0 FPS (丟幀延遲)** | 啟用 **1.35x 時間動態平滑阻尼** 抑制抖動 | 暫停 3D 即時旋轉，僅輸出靜態投影 |
| **Phase 4: Governance**| 幀緩衝物理清零 (zdr_cleanup) | ssert weakref is None | 顯存殘留 (ef is not None) | 執行 .zero_() 抹除並強制垃圾回收 | 拋出 CRITICAL 終止異常，重置緩衝區 |
| **Phase 4: Governance**| 影音同步指紋 (stream_receipt) | SHA-256 幀指紋驗證通過 | 雜湊校驗分叉 | 標記損壞幀並丟棄，回退至前一有效幀 | 發布 Audit Alert 並記錄 WORM 日誌 |
