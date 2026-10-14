# PHANToM Grid 技術白皮書：展示級提詞與即時 3D 時空視覺化流水線 (PG-MOD-09-VIS)

**模組代號**：PG-MOD-09-VIS
**抽屜路徑**：04_功能模組庫_Level2_Modules/teleprompter_streamer/
**規範版本**：v2.4.0-phantom

---

### 圖一：系統總體架構與拓撲圖

```mermaid
graph TD
    Client["DiT Pipeline & Critic Core"] --> Ingress["Phase 1: Ingress Gateway & Typography Validator"]
    Ingress --> Staging["Phase 2: Screen Estate Staging & Ring Allocator"]
    Staging --> Phase3["Phase 3: Dual-Stream Engine (60 FPS & 1.35x Damping)"]
    Phase3 --> GovernanceChain["Phase 4: Governance & ZDR Purge (0xAA -> 0x00)"]

```

### 圖二：全生命週期時序互動流向圖 (sequenceDiagram)

```mermaid
sequenceDiagram
    autonumber
    actor System as Pipeline / Critic Core
    participant GW as Phase 1: Ingress Gateway
    participant Guard as Phase 2: Screen Estate Staging
    participant Triton as Phase 3: 3D Geodesic Projector
    participant Streamer as Phase 3: Script Teleprompter
    participant ZDR as Phase 4: ZDR Governance Engine

    System->>GW: 注入 4D 錨點、物理殘差與台詞 Script 幀
    GW->>GW: 檢查文字行長 (<=28 字安全、<=32 字極限) & 統帥銘牌隔離區
    GW->>Guard: 巡檢顯存 (< 50.0 GiB) 與排版版面比例 (32%~38%)
    Guard-->>GW: 水位與幾何佈局檢核通過

    par 雙流硬體管線並行
        GW->>Triton: 異步執行 4D 時空投影核心 (Stream 0)
        GW->>Streamer: 異步推送字幕排版串流 (Stream 1)
    end

    Triton-->>System: 輸出 60 FPS 視口幾何 (若 FPS < 50 觸發 1.35x 剛性阻尼)
    Streamer-->>System: 輸出 Screen Estate Maxima 提詞渲染幀

    System->>ZDR: 觸發幀緩衝區物理銷毀
    ZDR->>ZDR: 雙重覆寫 (0xAA -> 0x00) 並斷言 weakref is None
    ZDR-->>System: 簽發 WORM-VIS-N{Frame}-{SHA256} 審計回執

```

### 圖三：動態數值與阻尼狀態轉移圖 (stateDiagram-v2)

```mermaid
stateDiagram-v2
    [*] --> VIS_STANDBY: 畫布引擎初始化 / 雙流隊列預分配
    VIS_STANDBY --> INGRESS_CHECK: 接收 3D 幀與台詞數據
    
    INGRESS_CHECK --> VIS_CIRCUIT_BREAKER: VRAM >= 50GB 或文字破框超標 (熔斷退避)
    INGRESS_CHECK --> DUAL_STREAM_RUN: VRAM < 45GB 且版面安全
    
    state DUAL_STREAM_RUN {
        [*] --> TritonProject
        TritonProject --> TeleprompterRender: 雙流同步握手
        TeleprompterRender --> FPSMonitor: 監控渲染幀率
    }

    DUAL_STREAM_RUN --> NOMINAL_60FPS: FPS >= 50.0 (維持 1.0x 正常推流)
    DUAL_STREAM_RUN --> DAMPING_1_35X: FPS < 50.0 或殘差漂移 (1.35x 剛性幾何阻尼)

    NOMINAL_60FPS --> ZDR_FRAME_PURGE
    DAMPING_1_35X --> ZDR_FRAME_PURGE

    state ZDR_FRAME_PURGE {
        [*] --> BitwisePass1: 0xAA 滿版覆寫
        BitwisePass1 --> BitwisePass2: 0x00 清零覆寫
        BitwisePass2 --> AssertWeakref: assert weakref is None
        AssertWeakref --> WORMSeal: 簽發 WORM 視覺存證
    }

    ZDR_FRAME_PURGE --> INGRESS_CHECK: 進入下一幀

```

### 圖四：安全邊界、顯存熔斷與排版隔離圖 (graph LR)

```mermaid
graph LR
    subgraph Layout_Boundaries["[Screen Estate 視覺排印邊界]"]
        LB1["單行台詞字數: <= 28 字 (安全) / 32 字 (極限)"]
        LB2["垂直視覺覆蓋比: 78% ~ 86.4% 飽滿佈局"]
        LB3["統帥銘牌絕對隔離區: (1440,32,1888,120) 嚴禁遮擋"]
    end

    subgraph System_Safety_Boundaries["[顯存與幀率硬邊界]"]
        SB1["顯存硬熔斷紅線: 50.0 GiB"]
        SB2["幀率降級閾值: FPS < 50.0"]
    end

    subgraph Defense_Actions["[防護與處置動作]"]
        DA1["自動換行並縮放字級 (42px -> 36px)"]
        DA2["1.35x 剛性幾何阻尼插值衰減"]
        DA3["熔斷拒絕並安全退避"]
        DA4["雙重位元物理清零 (0xAA -> 0x00)"]
    end

    LB1 --> DA1
    LB2 --> DA1
    LB3 --> DA3
    SB1 --> DA3
    SB2 --> DA2
```

---

### 表一：系統資源調配、臨界邊界與防禦矩陣表

| 階段別 (Phase) | 核心監控指標 (Metric) | 正常工作規格 (Nominal Spec) | 臨界超標門檻 (Critical Boundary) | 自動防禦處置動作 (Action) | Fallback 逃生路徑 (Fallback Protocol) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress** | 字幕單行字元數 (`line_char_count`) | $\le 28$ 字元 | **$> 32$ 字元 (溢出風險)** | 觸發智能空格折行與字級自動等比縮小 | 強制截斷換行並標註換行符號 |
| **Phase 1: Ingress** | 統帥銘牌安全距離 (`badge_margin_px`) | $\ge 48\text{ px}$ | $< 48\text{ px}$ (吃字重疊風險) | 強制鎖定右上角專屬隔離區塊 | 重新平鋪版面，壓低副標題層級 |
| **Phase 2: Staging** | 視覺顯存佔用水位 (`vis_vram_peak`) | $\le 45.0\text{ GiB}$ | **$> 50.0\text{ GiB}$ (硬熔斷)** | 觸發顯存集體硬熔斷，拒絕新幀分配 | 降級為純文字 ASCII 控制台模式 |
| **Phase 2: Staging** | 垂直畫面覆蓋率 (`vertical_coverage`) | $86.4\%\ (\ge 78\%)$ | $< 78\%$ (死黑空洞違規) | 自動擴展走勢圖或數據矩陣填充全版面 | 啟用三欄高密度華爾街深色底板 |
| **Phase 3: Compute** | 畫面推流幀率 (`stream_fps`) | $\ge 60.0\text{ FPS}$ | **$< 50.0\text{ FPS}$ (丟幀延遲)** | 啟用 **$1.35\times$ 時間動態平滑阻尼** 抑制抖動 | 暫停 3D 即時旋轉，僅輸出靜態投影 |
| **Phase 4: Governance**| 幀緩衝物理清零 (`zdr_cleanup`) | `assert weakref is None` | 顯存殘留 (`ref is not None`) | 執行雙重位元覆寫 (`0xAA` $\rightarrow$ `0x00`)、`gc.collect()` | 拋出 CRITICAL 終止異常，重置緩衝區 |
| **Phase 4: Governance**| 影音同步指紋 (`stream_receipt`) | SHA-256 幀指紋驗證通過 | 雜湊校驗分叉 | 標記損壞幀並丟棄，回退至前一有效幀 | 發布 Audit Alert 並記錄 WORM 日誌 |
