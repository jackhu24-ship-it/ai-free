# PHANToM Grid 技術白皮書：4d-spatiotemporal-anchor
**模組代號**：PG-MOD-01-ANC  
**模組名稱**：4D 時空流形錨定點引擎 (Spatiotemporal Manifold Anchor Engine)  
**架構階層**：`04_功能模組庫_Level2_Modules/4d_spatiotemporal_anchor/`  
**上游依賴**：DiT Guidance Adapter / 影片逆向時空幀抽取器 (`video_reverse_extractor.py`)  
**下游介面**：神經外觀渲染器 (SPEC_02), 多卡雙流排程器 (SPEC_03), 中央總裝編排大腦 (SPEC_13)  
**規範版本**：v2.5.0-phantom-titan  
**安全等級**：ISO 26262 ASIL-D 零腦裂幾何防禦  

---

### 📁 模組實體檔案結構樹狀圖 (架構抽屜宣告)

```text
PHANTOM_GRID_Aria_Titan/
├── 01_頂層總綱與架構_Specs/
│   └── SPEC_01_Aria_Reverse_Engineering.md         # [本檔案] 4D 時空流形錨定點四圖一表白皮書
├── 04_功能模組庫_Level2_Modules/
│   └── 4d_spatiotemporal_anchor/
│       ├── spatiotemporal_anchor.py                 # Level 2 核心: 4D 時空流形錨定器 (se(3) 測地曲率與阻尼)
│       ├── geodesic_curvature.py                   # Level 2: 測地線幾何曲率度量與 SVD 流形投影
│       ├── fused_spatiotemporal.py                 # Level 2: 時空特徵融合與 GRU 時序濾波器
│       ├── epipolar_critic.py                      # Level 2: 對極幾何批判與光度誤差檢驗
│       ├── defense_engine.py                       # Level 2: 數值邊界硬熔斷與安全看門狗
│       ├── vram_guard_scheduler.py                 # Level 2: 顯存 50GB 熔斷硬門禁調度器
│       ├── multi_gpu_dual_stream_scheduler.py      # Level 2: 跨 GPU 非同步雙流覆蓋排程
│       └── orchestrator_dashboard.py               # Level 2: 錨定流監控與狀態觀測面板
└── 07_混沌門禁驗收_Level5_Tests/
    └── test_anchor_closure.py                      # Level 5: 錨定點單元閉環與 ZDR 零殘留物理銷毀驗收
```

---

### 圖一：系統總體架構與拓撲圖 (`graph TD`)

```mermaid
graph TD
    VideoInput["時序點雲與視訊幀輸入 (B, T, N, 3)"] --> Phase1["Phase 1: Ingress Gateway & Contract Guard"]
    PoseInput["相機軌跡位姿序列 (B, T, 4, 4)"] --> Phase1

    subgraph VRAMGuard["顯存門禁與合約哨兵 (VRAMGuard <= 50.0 GiB)"]
        Phase1 -->|"VRAM < 45GB / 幾何格式檢驗"| SO3_Check["SO(3) 特殊正交群檢驗與 SVD 投影"]
        Phase1 -->|"> 50GB 熔斷"| MeltdownTrip["Hard Backoff / 請求阻斷"]
    end

    subgraph ManifoldCompute["Phase 2 & 3: 4D 時空流形解算與阻尼引擎"]
        SO3_Check --> GeodesicCurv["se(3) 測地曲率解算: tr(R1^T * R2)"]
        GeodesicCurv --> EMA_Filter["EMA 殘差平滑濾波 (alpha = 0.20)"]
        EMA_Filter --> DampingFSM["動態阻尼狀態機 (1.35x / Fallback Gate)"]
        DampingFSM --> SpatioProj["時空座標剛性投影: (P + t) / Damping"]
        SpatioProj --> TemporalFusion["GRU 時序融合特徵層 (32 -> 64)"]
    end

    subgraph GovernanceChain["Phase 4: 治理審計與 ZDR 物理銷毀"]
        TemporalFusion --> OutAnchor["錨定特徵張量輸出 (Grounded Anchor Tensor)"]
        TemporalFusion --> ZDR["ZDR: 原地 .zero_() 覆寫與 Weakref 銷毀確認"]
        ZDR --> SHA256Receipt["SHA-256 不可篡改狀態指紋日誌"]
    end
```

---

### 圖二：全生命週期時序互動流向圖 (`sequenceDiagram`)

```mermaid
sequenceDiagram
    autonumber
    actor DiT as 上游逆向提取器 (Reverse Extractor)
    participant GW as Ingress 閘道哨兵
    participant SVD as SO(3) 正交投影器
    participant Curv as 測地曲率計算器
    participant FSM as EMA 阻尼狀態機
    participant Fuse as GRU 時序融合模組
    participant ZDR as ZDR 物理銷毀署
    participant Audit as 審計金庫日誌

    DiT->>GW: 傳入 (B, T, N, 3) 點雲與 (B, T, 4, 4) 位姿矩陣
    GW->>GW: 核查顯存水位 (<50GB) 與矩陣有效性
    GW->>SVD: 提交旋轉矩陣 R_seq 進行 SO(3) 檢驗
    SVD->>SVD: 計算 det(R)；若 |det(R) - 1.0| > 1e-4 啟動 SVD 投影
    SVD-->>Curv: 移交乾淨正交流形矩陣 R_seq_clean
    Curv->>Curv: 解算相鄰幀相對旋轉及測地夾角 θ = acos((tr - 1)/2)
    Curv-->>FSM: 提交最大測地曲率 max_curv
    FSM->>FSM: EMA 殘差平滑更新: res = 0.8 * res_prev + 0.2 * max_curv
    alt EMA 殘差 <= 0.08
        FSM->>Fuse: 標稱狀態 (1.0x 無衰減)
    else 0.08 < EMA 殘差 <= 0.20
        FSM->>Fuse: 觸發 1.35x 剛性收縮阻尼平滑
    else EMA 殘差 > 0.20
        FSM->>FSM: 進入 Fallback 狀態，逃生計數器 +1
        alt 連續逃生幀 >= 10
            FSM->>Fuse: 觸發 REINIT 警報並重置錨定基底
        else
            FSM->>Fuse: 套用 2.5x 極限阻尼隔離
        end
    end
    Fuse->>DiT: 交付融合時空特徵張量 (B, 64)
    Fuse->>ZDR: 觸發中介計算張量銷毀指令
    ZDR->>ZDR: 原地 .zero_() 清零並驗證 weakref is None (0.00MB 殘留)
    ZDR->>Audit: 簽發 SHA-256 狀態指紋收執
    Audit-->>DiT: 放行完成回執
```

---

### 圖三：動態數值與阻尼狀態轉移圖 (`stateDiagram-v2`)

```mermaid
stateDiagram-v2
    [*] --> STANDBY: 模組就緒 / 靜態記憶體預分配
    STANDBY --> INGRESS_VERIFY: 接收點雲與相機軌跡
    
    INGRESS_VERIFY --> FAULT_MELTDOWN: 顯存 > 50GB 或矩陣含 NaN/Inf (硬阻斷)
    INGRESS_VERIFY --> MANIFOLD_PROJECT: 格式校驗 PASS

    state MANIFOLD_PROJECT {
        [*] --> DetCheck
        DetCheck --> SVD_Project: |det(R) - 1.0| > 1e-4
        DetCheck --> CurvatureCalc: det(R) == 1.0
        SVD_Project --> CurvatureCalc: U * V^T 投影完成
        CurvatureCalc --> EMA_Smooth: 計算測地曲率 θ
    }

    MANIFOLD_PROJECT --> NOMINAL_TRACKING: EMA 殘差 <= 0.08 (幾何平穩)
    MANIFOLD_PROJECT --> DAMPING_RIGID: 0.08 < EMA 殘差 <= 0.20
    MANIFOLD_PROJECT --> FALLBACK_ESCAPE: EMA 殘差 > 0.20 (幾何劇烈漂移)

    state DAMPING_RIGID {
        [*] --> Apply135: 施加 1.35x 剛性幾何阻尼抑制
    }

    state FALLBACK_ESCAPE {
        [*] --> EscapeInc: 逃生計數器 counter++
        EscapeInc --> ApplyMaxDamping: 套用 2.5x 幾何鉗位
    }

    FALLBACK_ESCAPE --> ANCHOR_REINIT: counter >= 10 達到逃生上限
    ANCHOR_REINIT --> NOMINAL_TRACKING: 重置歷史幾何基準點

    NOMINAL_TRACKING --> GOVERNANCE_ZDR: 輸出前向時空特徵
    DAMPING_RIGID --> GOVERNANCE_ZDR: 輸出阻尼時空特徵
    FALLBACK_ESCAPE --> GOVERNANCE_ZDR: 輸出鉗位時空特徵

    state GOVERNANCE_ZDR {
        [*] --> InPlaceZero: 中介張量 .zero_() 覆寫
        InPlaceZero --> WeakrefAudit: 斷言 weakref is None
        WeakrefAudit --> WORM_Receipt: 計算 SHA-256 狀態指紋
    }

    GOVERNANCE_ZDR --> STANDBY: 週期完成，歸還緩衝區
```

---

### 圖四：安全邊界、顯存熔斷與幾何防護隔離圖 (`graph LR`)

```mermaid
graph LR
    subgraph VRAM_Safety["顯存看門狗隔離帶 (VRAMGuard)"]
        V1["軟警戒線: 45.0 GiB (90%)<br/>觸發暫存垃圾回收"]
        V2["硬熔斷線: 50.0 GiB (100%)<br/>拒絕 Ingress 封包並發出 E-STOP"]
    end

    subgraph Manifold_Boundary["流形幾何防護合約"]
        M1["SO(3) 行列式容差: |det(R) - 1.0| <= 1e-4"]
        M2["測地曲率門檻: θ_nominal <= 0.08 rad"]
        M3["EMA 阻尼啟動點: ema_residual > 0.08"]
        M4["逃生計數極限: fallback_counter < 10 幀"]
        M5["數值完整性: NaN/Inf 檢測嚴格為 0"]
    end

    subgraph Defense_Action["自動化防禦處置"]
        A1["SVD 正交重投影 (U * V^T)"]
        A2["1.35x 剛性幾何空間阻尼平滑"]
        A3["2.5x 極限阻尼與基準點重置"]
        A4["ZDR 雙重物理銷毀 (0.00MB 殘留)"]
    end

    Manifold_Boundary --> Defense_Action
    VRAM_Safety --> Defense_Action
```

---

### 表一：系統資源調配、臨界邊界與防禦矩陣表

| 階段別 (Phase) | 監控指標 / 變數合約 | 正常規格 (Nominal) | 臨界超標門檻 (Critical) | 自動防禦處置動作 (Action) | Fallback 逃生路徑 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress** | 顯存水位 (`vram_usage`) | $\le 45.0\text{ GiB}$ | $> 50.0\text{ GiB}$ | 拒絕當前幀輸入，觸發顯存熔斷警報 | 丟棄幀並使用上一安全幀快照補間 |
| **Phase 1: Ingress** | 旋轉矩陣行列式偏差 | $|\det(R) - 1.0| \le 10^{-4}$ | $|\det(R) - 1.0| > 10^{-4}$ | 啟動 SVD 分解進行流形投影 ($R \leftarrow U V^T$) | 回退至單位正交旋轉矩陣 $I_{3\times 3}$ |
| **Phase 2: Staging** | 點雲特徵維度合約 | $(B, T, N, 3)$ 浮點張量 | 維度不匹配或含 NaN/Inf | 拋出合約異常並隔離異常批次 | 替換為歷史有效幾何中心座標 |
| **Phase 3: Compute** | EMA 平滑測地殘差 | $\text{res} \le 0.08\text{ rad}$ | $0.08 < \text{res} \le 0.20\text{ rad}$ | 施加 **1.35x 剛性幾何阻尼衰減** | 縮減空間特徵位移半徑 |
| **Phase 3: Compute** | 連續逃生幀計數 | $\text{fallback\_count} < 10$ | $\text{fallback\_count} \ge 10$ | 觸發 **REINIT 錨定基準重置** | 重建全域時空世界座標系原點 |
| **Phase 4: Governance**| 中介幾何張量銷毀 (ZDR)| 計算完成後弱引用歸零 | 弱引用對象存活 (`ref is not None`) | 強制執行 `.zero_()` 就地置零、`del`、`gc.collect()` | 觸發硬性 Assert 阻斷管線防止洩漏 |
| **Phase 4: Governance**| 特徵指紋審計 | SHA-256 雜湊日誌落地 | 指紋計算逾時或校驗失敗 | 非同步重試並將 Audit Hash 壓入全域鏈 | 降級輸出本地 Memory Audit Hash |
