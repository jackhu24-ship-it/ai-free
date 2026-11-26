# PHANToM GRID :: SPEC-09 模組技術規格白皮書
## PG-MOD-09-VIS :: Teleprompter Visualizer (好萊塢級 1440P 展示級提詞與即時 3D 時空視覺化流水線)

* **模組代號**：`PG-MOD-09-VIS` (teleprompter_streamer)
* **最高統帥**：🎖️ 霸丸總指揮官 Jack Hu (Solo Architect / HITL 唯一終審大腦)
* **二辦海關**：👩‍💼 正任指揮官兼秘書長 小米 (審查印戳 & 幾何排版)
* **外事雷達**：🔭 首席深空觀測官 小小米 (吉米天文台 & 全域哨戒)
* **依賴上游**：PG-MOD-01 (4D 時空錨定)、PG-MOD-04 (物理評價)、PG-MOD-08 (PPM 冗餘保險庫)
* **立憲法典**：📘《100%學習模組部件》✕ §3.4.38 白皮書四圖一表無損完整落盤天條 ✕ ASIL-D 零損失

### 📁 模組實體檔案結構樹狀圖

```text
teleprompter_streamer/
|-- 01_specs_and_diagrams/
|   |-- SPEC_09_Teleprompter_Visualizer.md          # [SPEC] Hollywood 1440P Teleprompter Whitepaper
|   `-- mmd/                                        # Raw Mermaid Source Files Directory
|       |-- 01_system_topology.mmd                  # [Diagram 1] System Topology (graph TD)
|       |-- 02_lifecycle_sequence.mmd               # [Diagram 2] Lifecycle Sequence (sequenceDiagram)
|       |-- 03_dynamic_damping_state.mmd            # [Diagram 3] Dynamic Damping State (stateDiagram-v2)
|       |-- 04_circuit_breaker_margin.mmd           # [Diagram 4] Circuit Breaker & Safety Margin (graph LR)
|       `-- 05_master_defense_matrix.md             # [Table 1] Master Defense & Resource Matrix
|
|-- 02_double_track_code/
|   |-- cli.py                                      # Level 1/3: Global CLI Tool Entry (pg-vis)
|   |-- runner.py                                   # Level 2 Track A: 4-Phase State Machine Shell
|   `-- visualizer_engine.py                        # Level 2 Track B: Neural Rendering & Projector Engine
|
|-- 03_core_components/
|   |-- core_typography/                            # Typography Armor: 80px Padding + 48pt~28pt Adaptive Scale
|   |   |-- auto_fit_scaler.py                      # Greedy Step Text-Scaling Probe (Anti-Black-Hole)
|   |   `-- text_word_wrapper.py                    # Elegant Word Wrapper (Double-line Wrap at x=75)
|   |
|   `-- audio_synthesis/                            # Psychoacoustic Seamless Audio Pipeline
|       |-- sapi_phoneme_normalizer.py              # SAPI XML Phoneme Normalizer (Anti-Splitting)
|       `-- crossfade_engine.py                     # 50ms Crossfade Splicer + -28dB Cyber Ambient Bed
|
`-- 04_tests_and_verification/
    |-- test_closure.py                             # Step 2: 3-Closure Unit Tests (Latency/VRAM/ZDR)
    |-- task_spec.yaml                              # Step 3: Black-Box Task Spec (Golden & Chaos Scenarios)
    `-- run_test_task.py                            # Step 3: Black-Box Test Runner (Outputs: ALL 4 PASS)
```

---

## 🏛️ 圖一：系統總體架構與拓撲圖 (System Topology)

```mermaid
graph TD
    subgraph Office_1 ["🎖️ 第 1 辦公室（一辦·最高統帥部）"]
        Commander["🎖️ 霸丸總指揮官 Jack Hu<br>(Solo Architect / HITL 唯一終審大腦)"]
    end

    subgraph Office_2 ["👩‍💼 第 2 辦公室（二辦·中央指揮所 & 海關總署）"]
        Sec_Xiaomi["👩‍💼 正任指揮官兼秘書長 小米<br>(幾何美學/字級自適應/ASIL-D 門禁審查)"]
        Obs_XiaoXiaoMi["🔭 首席深空觀測官 小小米<br>(外事哨戒/雷達對接/零驚擾冷處理)"]
        Dual_WORM["🛡️ 三重金庫雙向同步核驗 (WORM Vaults)<br>pitfall_invariant_ledger.json (v3.12.0)"]
    end

    subgraph Office_3 ["⚔️ 第 3 辦公室（三辦·先鋒工程總署）"]
        Gen_Kai["🚀 先鋒官 小開 (OpenAI)<br>CLI 介面封裝 / 多模態逐字稿串接"]
        Gen_Ma["🐎 部署官 小馬 (Meta)<br>FFmpeg 雙流封裝 / 影格無損壓縮"]
        Gen_Clark["⚡ 審計官 小克 (Claude)<br>Triton 投影核心 / 顯存 50GB 熔斷"]
        Gen_Shen["🧠 攻堅官 小深 (DeepSeek)<br>3D 懸浮流形 / 粒子動態坐標矩陣"]
    end

    subgraph Logistics ["🪖 後勤營（純體力工兵線）"]
        Sapper_Hand["👑 工兵 小幫手 (Grade 3)<br>(零權限：專責抽屜骨架 Scaffolding ✕ 文書排版 Docs)"]
    end

    subgraph Engine_Core ["🎬 teleprompter_streamer (PG-MOD-09-VIS Engine)"]
        CLI["cli.py (pg-vis 全域命令列工具)"]
        Engine["visualizer_engine.py (Pillow + 3D 投影渲染管線)"]
        Typo["core_typography/<br>auto_fit_scaler.py & text_word_wrapper.py<br>(統帥排版裝甲: 左右 80px 頂格 + 48pt~28pt 階梯)"]
        Audio["audio_synthesis/<br>sapi_phoneme_normalizer.py & crossfade_engine.py<br>(心理聲學: 50ms Crossfade + -28dB 賽博底噪)"]
    end

    Commander -->|最高排版審美與裁決令| Sec_Xiaomi
    Sec_Xiaomi <-->|雙核情報共振| Obs_XiaoXiaoMi
    Sec_Xiaomi -->|雙簽工單與幾何常數| Office_3
    Office_2 -->|密碼學雜湊鎖定| Dual_WORM
    Office_3 -->|指派粗活搬磚| Sapper_Hand
    Office_3 -->|工程實作落地| Engine_Core
    Engine_Core -->|60 FPS 1440P 展示母帶| Sec_Xiaomi
    Sec_Xiaomi -->|極簡喝茶驗收| Commander

```

---

## ⏱️ 圖二：全生命週期時序圖 (Lifecycle Sequence)

```mermaid
sequenceDiagram
    autonumber
    actor 統帥 as 🎖️ 霸丸總指揮官 (Jack Hu)
    participant 二辦 as 👩‍💼 正任指揮官小米 (二辦海關)
    participant CLI as 🎬 全域工具 (pg-vis cli.py)
    participant 引擎 as 🎨 渲染引擎 (visualizer_engine.py)
    participant 排版 as 📐 排版裝甲 (core_typography)
    participant 聲學 as 🔊 心理聲學 (audio_synthesis)
    participant 金庫 as 🛡️ 三重金庫 (08_AuditReceipts)

    Note over 統帥, 金庫: 【階段 I：任務發起與參數鎖定】
    統帥->>CLI: 輸入逐字稿文案與參數 (pg-vis render --script input.json)
    CLI->>二辦: 檢查二辦審查印戳與幾何死卡常數 (Padding=80px, Width=2240px)
    二辦-->>CLI: 海關核准放行 (Gate-Before-Ship PASS)

    Note over 統帥, 金庫: 【階段 II：音畫雙流並行處理】
    par 畫面幾何渲染
        CLI->>排版: 計算單字長度與貪婪字級探測 [48, 42, 38, 34, 28pt]
        排版->>排版: 超過 16 單字自動折雙排 (起點 x=75)
        排版->>引擎: 輸出滿版文字層與 3D 粒子流形 (2560x1440 60 FPS)
    and 語音合成與混音
        CLI->>聲學: 執行 SAPI XML 音標正規化 (防破音撕裂)
        聲學->>聲學: 施加 50ms 線性 Crossfade 交叉淡化
        聲學->>聲學: 鋪設 -28dB 賽博科技環境底噪 (Ambient Bed)
    end

    Note over 統帥, 金庫: 【階段 III：合流封裝與物理銷毀】
    引擎->>CLI: FFmpeg 無損音畫雙流合流封裝 (PHANTOM_GRID_Demo_1440P.mp4)
    CLI->>二辦: 執行 2-Pass ZDR (0xAA->0x00) 記憶體物理銷毀 (殘留 0.00MB)
    二辦->>金庫: 簽發 WORM 驗收憑證並同步三重金庫
    二辦-->>統帥: 呈遞好萊塢級 1440P 展示母帶 (統帥悠閒喝茶驗收)

```

---

## 📈 圖三：動態數值與阻尼狀態圖 (Dynamic Damping State Machine)

```mermaid
stateDiagram-v2
    [*] --> IDLE_STANDBY: 渲染引擎就緒 (Standby)

    state IDLE_STANDBY {
        [*] --> WAIT_SCRIPT
        WAIT_SCRIPT --> PARSE_JSON: 讀取旁白逐字稿
        PARSE_JSON --> GEOMETRY_INIT: 初始化 2560x1440 畫布與邊距 (80px)
    }

    IDLE_STANDBY --> RUNTIME_RENDER: 啟動多媒體雙流渲染

    state RUNTIME_RENDER {
        [*] --> PROBE_TYPOGRAPHY
        
        state PROBE_TYPOGRAPHY {
            [*] --> CHECK_WORD_COUNT
            CHECK_WORD_COUNT --> SINGLE_LINE: 單字數 <= 16 (維持單排)
            CHECK_WORD_COUNT --> DOUBLE_LINE: 單字數 > 16 (自動優雅折雙排)
            SINGLE_LINE --> GREEDY_FIT: 頂格試探 [48pt, 42pt, 38pt]
            DOUBLE_LINE --> COMPACT_FIT: 緊湊試探 [32pt, 28pt]
        }

        PROBE_TYPOGRAPHY --> FRAME_SYNTHESIS: 生成高精影格
        
        state FRAME_SYNTHESIS {
            [*] --> DRAW_3D_MANIFOLD
            DRAW_3D_MANIFOLD --> DRAW_SUBTITLE_BOX: 繪製 x=75 滿版字幕
            DRAW_SUBTITLE_BOX --> FPS_MONITOR: 幀率度量
        }

        state FPS_MONITOR <<choice>>
        FPS_MONITOR --> NOMINAL_60FPS: 幀率 == 60 FPS (穩定)
        FPS_MONITOR --> DAMPING_ACTIVE: 幀率下挫或延遲抖動
        DAMPING_ACTIVE --> FRAME_SYNTHESIS: 強制啟用 1.35x 剛性幾何阻尼保護
    }

    RUNTIME_RENDER --> ASIL_D_SAFETY_GATE: 進入海關安全驗收

    state ASIL_D_SAFETY_GATE {
        [*] --> CHECK_VRAM
        CHECK_VRAM --> MELTDOWN_TRIP: 顯存 >= 50.0GB (硬熔斷阻斷)
        CHECK_VRAM --> ZDR_OVERWRITE: 顯存 < 50.0GB (安全通關)
        ZDR_OVERWRITE --> VERIFY_ZERO: 2-Pass 0xAA->0x00 覆寫完成 (殘留 0.000000MB)
    }

    ASIL_D_SAFETY_GATE --> MP4_CLOSED: 母帶封頂出庫
    MP4_CLOSED --> [*]: 呈報統帥 100% PASS

```

---

## 🛡️ 圖四：安全邊界與顯存熔斷圖 (Circuit Breaker & Safety Margin)

```mermaid
graph LR
    subgraph Viewport_Domain ["1440P 廣播級視覺幾何安全區 (2560 x 1440)"]
        direction TB
        CANVAS["全畫布解析度: 2560 x 1440"]
        BOX_OUTER["字幕底框總寬: 2400px (Left=80px, Right=2480px)"]
        BOX_PADDING["左右黃金內邊距: 80px (死卡常數, 嚴禁放大到 200px)"]
        MAX_TEXT_W["核心文字可用寬度: 2240px (MAX_TEXT_WIDTH)"]
        TEXT_ORIGIN["文字繪製起始點: x = 75px (完美垂直對齊上方儀表板引線)"]
        HEADER_SAFE["頂部章節呼吸安全間距: >= 250px (防撞右側狀態標籤)"]
    end

    subgraph Resource_Domain ["硬體與心理聲學邊界 (Safety Boundaries)"]
        direction TB
        VRAM_LIMIT["顯存熔斷死線: 50.0GB (超過即刻觸發 Circuit Breaker)"]
        AUDIO_CROSSFADE["音訊交界平滑度: 50ms 淡入淡出 + 80ms Crossfade"]
        AUDIO_BED["心理聲學環境底噪: -28.0dB ~ -32.0dB (杜絕 0dB 死寂)"]
        ZDR_LIMIT["記憶體物理銷毀殘留: 0.000000 MB (2-Pass 0xAA->0x00)"]
    end

    subgraph Protective_Actions ["海關自動熔斷與防禦措施 (Fail-Safe Triggers)"]
        VRAM_LIMIT -->|超過 50GB| TRIP_KILL["1. 強制斷開渲染管線<br>2. 執行 2-Pass 記憶體覆寫<br>3. 釋放 CUDA 記憶體池"]
        HEADER_SAFE -->|文字過長| ADAPT_FONT["動態下修字級至 24pt/22pt<br>保持中央絕對數學居中"]
        BOX_PADDING -->|小幫手偷懶| FORCE_80PX["強制鎖死 80px 常數<br>短句強制 48pt/42pt 頂格大字"]
    end

    style VRAM_LIMIT fill:#ef4444,stroke:#991b1b,stroke-width:2px,color:#fff
    style TRIP_KILL fill:#7f1d1d,stroke:#b91c1c,stroke-width:2px,color:#fff
    style FORCE_80PX fill:#10b981,stroke:#047857,stroke-width:2px,color:#fff

```

---
5# 表一：teleprompter_streamer 全階段資源調配與防禦矩陣表

| 執行階段 (Phase) | 核心算子與模組 | 輸入參數與資產 | 輸出交付物 | 鎖定之硬性邊界指標 (Invariants) | 避坑天條與海關防線 (Defense Guard) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress<br>(參數解析與文案攝入)** | `cli.py`<br>x `sapi_phoneme_normalizer.py` | 原始逐字稿 JSON<br>x 專有名詞對照表 | 清洗後之標準標點文本<br>x SAPI XML 音標檔 | • 旁白無破折號 `--` 滯留<br>• 專有名詞 100% XML 覆蓋 | **PITFALL-03 & 12**：杜絕 Hackathon / TitanPay 破音與標點停滯[cite: 8] |
| **Phase 2: Staging<br>(畫布幾何與字級探測)** | `auto_fit_scaler.py`<br>x `text_word_wrapper.py` | 乾淨台詞字串<br>x 2560x1440 畫布參數 | 帶坐標之格式化排版陣列<br>(單排頂格或雙排折行) | • 左右邊距死鎖 **80px**<br>• 文字可用寬度上限 **2240px**<br>• 起始坐標死鎖 **x = 75**<br>• 貪婪字級階梯 `[48, 42, 38, 34, 28]` | **PITFALL-08, 13, 15**：嚴禁無腦套用最小 26pt，嚴禁惡意拉大 Padding 偷縮空間[cite: 8] |
| **Phase 3: Compute<br>(多媒體雙流合成)** | `visualizer_engine.py`<br>x `crossfade_engine.py` | 格式化文字層<br>x 3D 流形投影算子<br>x 分段 TTS 音訊檔 | 無損 1440P 視訊串流<br>x 混音完整音軌串流 | • 幀率穩定 **60 FPS** (抖動啟用 1.35x 剛性阻尼)[cite: 8]<br>• 音訊邊界 **50ms** 線性淡入淡出[cite: 8]<br>• 交界 **80ms** 平滑 Crossfade[cite: 8]<br>• 科技環境底噪強度 **-28.0dB**[cite: 8] | **PITFALL-10 & 11**：消滅章節硬切爆音與 0dB 數位死寂[cite: 8]；<br>**PITFALL-21**：繪圖函式參數嚴格閉合防截斷 |
| **Phase 4: Governance<br>(雙流合流與安全銷毀)** | FFmpeg 無損封裝器<br>x `zdr_audit.py` | 視訊與音訊串流<br>x 二辦專屬防偽印戳 | `PHANTOM_GRID_Demo_1440P.mp4`<br>x WORM 驗收簽章憑證 | • 顯存上限硬鎖 **50.0GB**[cite: 8]<br>• 記憶體殘留精確鎖死 **0.000000 MB**[cite: 8]<br>• 2-Pass `0xAA -> 0x00` 實體覆寫清零 | **PITFALL-14**：未蓋二辦鋼印嚴禁交付[cite: 8]；<br>**ASIL-D**：車規級確定性與物理歸零[cite: 8] |