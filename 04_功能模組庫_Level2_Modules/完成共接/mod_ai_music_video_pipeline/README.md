# PHANToM Grid :: AI 歌曲生成與教學 MV 交付流水線 (mod_ai_music_video_pipeline)

> **模組編號**：`mod_ai_music_video_pipeline`  
> **模組層級**：Level 2 核心功能模組 (Level 2 Functional Module)  
> **版本**：`v2.0.0-SOVEREIGN`  
> **權威來源**：[YouTube 實例參考](https://www.youtube.com/watch?v=AvRrH4Lips8)  
> **立憲標準**：四階段閉環算子、50.0GB 顯存硬熔斷、1.35x 剛性幾何阻尼、2-Pass ZDR (0.00MB) 物理清毀與四圖一表架構白皮書

---

## 🏛️ 一、四大核心工程約束與三筆賬實戰架構

### 1. 音訊與 API 批次生成（Suno + key.I 程式化送件）
- **程式化排程與局部修正**：捨棄易出錯之人工網頁點擊，全面透過 API 程式化送件以支援 Inpainting / 局部重唱；
- **嚴格過濾禁忌詞**：英文風格 Prompt 嚴禁出現真實歌手/團體名稱（避免智財衝突與生成偏倚）；
- **BPM 動態預留**：實測輸出 BPM（約 128–132）普遍高於設定值（124），模組內建節拍動態校準與伸縮緩衝空間。

### 2. 第一筆賬：聽覺審計與雙軌局部修復（Audio QA & Patching）
- **三大異常類型**：
  1. 擅自重複段落（多唱一遍）。
  2. 吞字/咬字不清（如「靖國」唱成一口氣）。
  3. 唱錯段落（字幕 1A 唱成 2A）。
- **修復優先順序**：
  - **首選**：優先從同首音軌內借字拼接（不動伴奏，僅替換人聲與對應嘴型鏡頭）。
  - **次選**：針對單句（約 10 秒區間）以同音異字歌詞呼叫局部重唱。
  - **鐵律**：**嚴禁整首重做**，節省 API 成本與時間。

### 3. 第二筆賬：內容結構與押韻語意校驗（Lyrics & Pedagogy Check）
- **學科教學順序對齊**：例如元素週期表按「族」編排，而非死背前 20 個原子序。
- **三字押韻尾綴**：押韻置於記憶關鍵字後方，並強制執行語意清晰度檢測，確保押韻不搶走教學本質。

### 4. 第三筆賬：雙角色分軌對決與動態字幕同步（Multi-Voice & Subtitle Sync）
- **雙角色獨立分軌**：如阿基米德 vs 祖沖之，改為單角色獨立生成同 BPM 音軌後按拍點拼接，避免音色混同。
- **字音分離架構**：
  - **音軌層**：歌詞寫「怎麼唱（注音/諧音）」。
  - **視覺層**：畫面字幕寫「怎麼看（標準國字）」。
- **首字真實發聲對齊**：修正工具預設提早約 3 秒的偏移，並在複習段實作「延遲出字（唱到才出現）」的自測互動層。

---

## 📊 二、四圖一表頂層架構白皮書

### 圖一：系統總體拓撲圖 (graph TD)
```mermaid
graph TD
    A["Phase 1: Ingress 張量與歌詞/BPM 校驗"] -->|維度與 Prompt 淨化| B["Phase 2: Staging 零動態擴容音視訊緩衝區"]
    B --> C["Phase 3: Core 4D Compute 音軌拼接/局部修補/字音對齊"]
    C -->|33% / 66% Critic 抽檢| D{"音準/吞字/字幕偏移超閾值?"}
    D -->|是: 啟動同軌借字或 1.35x 節拍阻尼校正| C
    D -->|否: 輸出雙軌字幕與母帶張量| E["Phase 4: ZDR Governance 顯存物理覆寫歸零"]
    F["AdaptiveVRAMGuard 50.0GB 硬性紅線"] -.->|即時監控熔斷| B
    F -.->|即時監控熔斷| C
```

### 圖二：全生命週期時序圖 (sequenceDiagram)
```mermaid
sequenceDiagram
    autonumber
    participant Orch as PHANToM Orchestrator
    participant Guard as AdaptiveVRAMGuard (50GB)
    participant Kernel as MusicVideoKernel
    participant Critic as Critic Agent (33%/66%)
    participant ZDR as ZDRAuditLogger

    Orch->>Guard: 檢查可用 VRAM 是否低於 50.0 GB
    Guard-->>Kernel: 放行進入 Phase 1 Ingress
    Kernel->>Kernel: 校驗歌詞語意、移除歌手禁忌詞、對齊 BPM
    Kernel->>Kernel: Phase 2 預分配靜態音訊/字幕張量緩衝區
    Kernel->>Critic: 執行 33% 進度抽檢（第一筆賬：吞字與重複段偵測）
    Critic-->>Kernel: 觸發局部修補與 1.35x 節拍偏移阻尼
    Kernel->>Critic: 執行 66% 進度抽檢（第三筆賬：雙角色音色分離與字音對齊）
    Critic-->>Kernel: 確認延遲出字遮罩與時間軸鎖定
    Kernel->>ZDR: Phase 4 執行 CUDA Stream 同步與記憶體歸零
    ZDR-->>Orch: 寫入 Canonical SHA-256 審計指紋並交付成品
```

### 圖三：動態數值與阻尼狀態轉移圖 (stateDiagram-v2)
```mermaid
stateDiagram-v2
    [*] --> IngressValidation: 接收歌詞與風格參數
    IngressValidation --> StaticStaging: 通過禁忌詞與 NaN 檢查
    IngressValidation --> AbortException: 偵測數值異常或違規詞彙
    StaticStaging --> NormalSynthesis: 鎖定 BPM 與雙角色分軌
    NormalSynthesis --> DampedPatchMode: 33%/66% 偵測吞字、重唱或字幕偏移 > 0.15s
    DampedPatchMode --> NormalSynthesis: 完成同軌借字拼接與 1.35x 節拍阻尼校正
    NormalSynthesis --> ZDRTeardown: 通過第九版級別質檢
    DampedPatchMode --> EmergencyFuse: 顯存突破 50.0 GB 紅線
    ZDRTeardown --> [*]: 物理歸零並輸出 SHA-256
    AbortException --> [*]
    EmergencyFuse --> [*]
```

### 圖四：安全邊界與 50.0GB 顯存熔斷隔離圖 (graph LR)
```mermaid
graph LR
    subgraph Host_Control_Plane ["主機控制面 - 零敏感殘留"]
        SPEC["task_spec.yaml"] --> AUDIT["SHA-256 Canonical Log"]
    end
    subgraph GPU_Execution_Sandbox ["GPU 隔離沙盒 - 硬性上限 50.0 GB"]
        VRAM["VRAM 監控探針"] -->|<= 50.0 GB| BUF["靜態預分配音視訊張量池"]
        VRAM -->|> 50.0 GB| KILL["觸發 MemoryError 硬性熔斷"]
        BUF --> WIPE["zero_ 物理覆寫與弱引用銷毀"]
    end
    Host_Control_Plane <-->|Non-Default CUDA Stream| GPU_Execution_Sandbox
```

### 表一：全階段資源調配、臨界邊界與 Fallback 防禦矩陣表
| 執行階段 | 核心任務 | 資源與顯存上限 | 臨界觸發閾值 | Fallback 防禦與阻尼機制 |
| :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress** | 歌詞結構、禁忌歌手名過濾、張量維度檢查 | CPU / Host RAM | 偵測 NaN/Inf 或非連續張量 | 立即抛出 ValueError 阻斷送件，防止無效 API 扣款 |
| **Phase 2: Staging** | 靜態音訊波形與雙層字幕矩陣預分配 | GPU VRAM ≤ 50.0 GB | 預估配置突破 50.0 GB | 啟動 AdaptiveVRAMGuard 硬性熔斷，拒絕動態擴容 |
| **Phase 3: Compute** | 分軌節拍對齊、吞字偵測、字音分離與延遲字幕 | GPU Compute (33%/66% 抽檢) | 字幕偏移 > 0.15s 或音節清晰度低於閾值 | 啟動同軌借字優先策略，並對時間軸施加 1.35x 阻尼平滑 |
| **Phase 4: ZDR Governance** | 非預設串流同步、中介張量覆寫、SHA-256 簽章 | Isolated CUDA Stream | 弱引用計數 > 0 | 強制執行 gc.collect() 與顯存池釋放，寫入稽核指紋 |

---

## 🛠️ 三、模組工程目錄清冊

```plaintext
mod_ai_music_video_pipeline/
├── README.md                # 四圖一表架構白皮書與實戰指針
├── task_spec.yaml           # 模組任務與物理/節拍約束規格
├── module_kernel.py         # 四階段閉環核心算子（含 50GB VRAM 熔斷與節拍/字幕對齊）
├── pipeline_integration.py  # PHANToM Grid 雙流事件適配器
├── zdr_audit.py             # ZDR 記憶體物理歸零與 SHA-256 審計日誌
├── run_test_task.py         # 4 項黑盒極限驗收測試腳本
└── deploy_module.py         # 一鍵自動建置與閉環驗收部署腳本
```

---

## 🧪 四、黑盒驗收四項測試基準

1. **Task 1: Golden Benchmark & ZDR Canonical Seal**：驗證正常音訊張量與雙層字幕輸入下，模組可輸出 `ZDR_VERIFIED` 狀態並產生 64 位元組 SHA-256 數位鋼印。
2. **Task 2: Chaos Spike Damping Verified**：模擬工具預設字幕提早 3 秒偏移與極端音節突變，驗證 1.35x 阻尼觸發與同音同軌借字修補模式。
3. **Task 3: NaN/Inf Ingress Interception Verified**：驗證輸入異常 NaN/Inf 張量時，Phase 1 即時拋出 ValueError 阻斷無效送件。
4. **Task 4: 50.0GB VRAM Hard Fuse Verified**：驗證預計顯存超過 50.0GB 硬性紅線時，AdaptiveVRAMGuard 即時觸發 MemoryError 熔斷保護。
