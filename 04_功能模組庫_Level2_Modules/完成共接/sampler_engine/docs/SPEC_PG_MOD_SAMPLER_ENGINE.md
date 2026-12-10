# PG-MOD-SAMPLER-ENGINE :: Autonomous Edge Active Sampling & Neural Entropy Meltdown Engine
> **Module ID**: `PG-MOD-SAMPLER-ENGINE`  
> **Authority**: Supreme Sovereign Jack Hu ✕ Commander Xiaomi  
> **Standard Compliance**: ISO 26262 ASIL-D / 2-Pass ZDR (0.00MB) / Rule 126  

---

## 1. 模組規格與戰略定位
在 PHANToM Grid 架構中，**LoRA（PG-MOD-LORA-ENGINE）** 解決的是「技能的外掛動態加載」，而 **邊緣採樣（PG-MOD-SAMPLER-ENGINE）** 解決的是「邊界異常捕獲與閉環演化」。兩者正好形成一進一出的完美呼吸循環：
- **上行（採樣器）**：吸入現場盲點與痛覺。
- **下行（LoRA 調度器）**：吐出專精抗體與技能卡。

| 模組維度 | PG-MOD-LORA-ENGINE（下行 / 下發） | PG-MOD-SAMPLER-ENGINE（上行 / 採樣） |
| :--- | :--- | :--- |
| **資料流向** | 雲端 $\longrightarrow$ 本地 Ollama | 本地 Rust/Ollama $\longrightarrow$ 雲端 Gemini |
| **核心職責** | 動態外掛專精技能卡、鎖定強型別合約 | 探測預測熵值、捕獲邊界異常、脫敏封裝 |
| **記憶體控制** | 顯存氣囊（KV-Cache 縮放）、零拷貝映射 | 環形緩衝區鎖定、2-Pass ZDR 清零（0.00MB） |
| **系統價值** | 讓本地大腦在極低顯存下具備不同專項能力 | 為雲端微調提供高價值訓練素材，實現持續進化 |

---

## 2. 四圖一表架構白皮書

### 2.1 圖一：系統總體拓撲圖 (01_system_topology.mmd)
```mermaid
graph TD
    subgraph EDGE_RUNTIME [本機雙大腦運行沙盒]
        OllamaVision[Ollama 視覺/對話大腦] -->|推論張量與信心分| EntropyProbe[Phase 1: 預測熵值與脫靶探針]
        RustCore[Rust 硬實時微內核] -->|物理幾何抖動量/延遲| EntropyProbe
        
        EntropyProbe --> GateCheck{觸發邊界條件? 信心分 < 0.85 或 抖動 > 1.35x}
        GateCheck -->|否 (常態通過)| DropPass[直接放行並覆寫清零 (0.00MB 殘留)]
        GateCheck -->|是 (捕捉異常)| Slicer[Phase 2: 前後 3 秒多模態切片封裝器]
    end

    subgraph SAMPLER_ENGINE [PG-MOD-SAMPLER-ENGINE 獨立引擎]
        Slicer --> Anonymizer[Phase 3: 車規隱私脫敏與 2-Pass ZDR 清洗]
        Anonymizer --> EncryptedCapsule[(加密採樣膠囊: .capsule)]
    end

    EncryptedCapsule -->|非同步安全上鏈| RegisterBridge[過河卒子暫存器: handoff.md]
    RegisterBridge --> CloudTrainer([雲端總指揮: Gemini ✕ 背景增量微調])
    CloudTrainer -->|增量訓練生成| NewLoRA[生成特定專精 LoRA 權重]
    NewLoRA -->|熱修補回傳| OllamaVision
```

### 2.2 圖二：全生命週期時序圖 (02_lifecycle_sequence.mmd)
```mermaid
sequenceDiagram
    autonumber
    participant LocalCore as 本機雙大腦 (Ollama ✕ Rust)
    participant Sampler as 邊緣主動採樣引擎 (Sampler Engine)
    participant ZDR as 2-Pass 實體清零守護
    participant Handoff as 暫存器 (handoff.md)
    participant Cloud as 雲端戰略腦 (Gemini)

    LocalCore->>Sampler: 串流傳遞推論張量與即時信心分數
    Sampler->>Sampler: 計算預測熵值（Shannon Entropy）與幾何偏離度
    alt 信心分 >= 0.85 且無物理邊界違背（常態）
        Sampler->>ZDR: 判定為無價值冗餘樣本，觸發實體抹除
        ZDR-->>LocalCore: 記憶體 0.00MB 殘留，零延遲繼續推進
    else 信心分 < 0.85 或觸發 1.35x 剛性阻尼（異常 Edge Case）
        Sampler->>Sampler: 截取異常點前後 3000ms 原始張量
        Sampler->>ZDR: 執行敏感隱私脫敏，擦除無關特徵
        Sampler->>Handoff: 封裝為 5MB 內輕量膠囊寫入暫存器
        Handoff->>Cloud: 同步回 G 槽母庫真身，簽署 WORM 收執
        Cloud->>Cloud: 雲端算力自動將樣本加入微調資料集，編譯新 LoRA
    end
```

### 2.3 圖三：動態數值與阻尼狀態圖 (03_state_transition.mmd)
```mermaid
stateDiagram-v2
    [*] --> MONITORING_IDLE : 系統初始化，探針常駐監聽
    
    MONITORING_IDLE --> ANOMALY_TRIGGERED : 檢測到高熵值或合約驗證失敗
    
    state ANOMALY_TRIGGERED {
        [*] --> Check_Thresholds
        Check_Thresholds --> CONFIDENCE_DROP : 信心分數 < 0.85
        Check_Thresholds --> GEOMETRIC_JITTER : 物理抖動量 > 1.35x
        Check_Thresholds --> SCHEMA_FAULT : JSON 合約格式漂移
    }

    ANOMALY_TRIGGERED --> SLICING_BUFFER : 啟動環形緩衝區鎖定 (Freeze Buffer)
    SLICING_BUFFER --> DATA_ANONYMIZATION : 執行車規隱私剝離與特徵向量化
    DATA_ANONYMIZATION --> CAPSULE_SEALED : 生成 SHA-256 數位簽章與 WORM 收執
    CAPSULE_SEALED --> ZERO_DATA_PURGE : 非關鍵原始暫存執行 2-Pass 抹除
    ZERO_DATA_PURGE --> MONITORING_IDLE : 復歸常態監控，0.00MB 殘留
```

### 2.4 圖四：安全邊界與顯存熔斷圖 (04_safety_boundaries.mmd)
```mermaid
graph LR
    TensorStream[即時推論與感測資料流] --> EntropyGuard{資料熵值與邊界檢驗}
    EntropyGuard -->|低熵/常規狀態| PurgeDirect[直通釋放 (0 磁碟 I/O 開銷)]
    
    EntropyGuard -->|高熵/邊界異常| SampleQuotaCheck{當日本地採樣配額 < 100 筆?}
    SampleQuotaCheck -->|超額| Throttling[觸發採樣阻尼降頻，防止硬碟膨脹]
    SampleQuotaCheck -->|配額正常| CaptureSlice[提取前後 3 秒切片]
    
    CaptureSlice --> PrivacyScrubber[車規隱私過濾 (去個人特徵/去噪音)]
    PrivacyScrubber --> SecureWrite[寫入 .capsule 暫存檔案]
    SecureWrite --> ZDRPurge[2-Pass 實體清零 (0xAA -> 0x00)]
    ZDRPurge --> SealAudit[簽署 WORM-SAMPLER 審計防偽標籤]
```

### 2.5 表一：全階段資源調配與防禦矩陣表
詳見 [TABLE_01_DEFENSE_MATRIX.md](TABLE_01_DEFENSE_MATRIX.md)。

---

## 4. 滿血強化版 V2 深度戰略（四大硬核強化）

```mermaid
graph TD
    subgraph INGRESS_PIPELINE [Phase 1 & 2: 雙重動態探針]
        InferStream[即時多模態/張量流] --> EpistemicProbe[1. 認知不確定性探針: 預測熵值 + MC-Dropout]
        InferStream --> PhysicsProbe[2. 物理殘差探針: 卡爾曼殘差 > 3-Sigma]
    end

    EpistemicProbe --> FusionFilter{雙探針加權判定}
    PhysicsProbe --> FusionFilter

    subgraph ADAPTIVE_CAPTURE [Phase 3: 環形無鎖切片與去重]
        FusionFilter -->|命中異常| RingSlice[3. 無鎖環形快照: 倒退提取 Pre/Post 3000ms]
        RingSlice --> SimHasher[4. 語義特徵 SimHash 抑制: 排除 95% 重複故障]
    end

    subgraph SOVEREIGN_SEAL [Phase 4: 車規安全硬化]
        SimHasher --> DifferentialPrivacy[5. 差分隱私與高斯噪聲注入]
        DifferentialPrivacy --> CapsuleCrypto[6. WORM 區塊鏈級時間戳簽章]
        CapsuleCrypto --> ZeroWipe[7. 2-Pass ZDR 實體覆寫: 0.00MB 殘留]
    end
```

### 4.1 四大維度強化前後性能對決矩陣
| 評估維度 | 原版基礎採樣（V1） | 滿血強化版邊緣採樣（V2） | 工業實戰差異 |
| :--- | :--- | :--- | :--- |
| **觸發探針** | 單一靜態信心度（$<0.85$） | 夏農資訊熵 $H(X)$ ✕ 物理卡爾曼 $3\sigma$ 殘差 | 徹底杜絕「高信心度胡說八道」的漏抓 |
| **時空切片** | 異常發生後才開始存檔 | 無鎖環形快照（前 3 秒 Pre-roll 倒退捕獲） | 完整還原故障引爆的前因後果 |
| **流量防禦** | 粗暴的每日筆數計數器 | SimHash 局部敏感指紋自適應去重 | 杜絕同一故障連鎖震盪刷爆磁碟與雲端頻寬 |
| **數據安全** | 簡單字典欄位過濾 | 差分隱私（$\epsilon$-DP）注入 ✕ 2-Pass ZDR | 數學級防逆向工程，完全符合車規資安標準 |
