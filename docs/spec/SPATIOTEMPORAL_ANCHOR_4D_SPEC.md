# PHANToM Grid: 4D 時空流形錨定器架構白皮書 (SpatiotemporalAnchor4D Spec)

## 一、系統總體架構拓撲圖 (Topology)

```mermaid
graph TD
    subgraph Ingress [Phase 1: Ingress 時空幾何驗收]
        P["4D 點雲流 (B, T, N, 3)"] --> Val["時空連續性與 NaN/Inf 檢驗"]
        R["相機 SE(3) 外參 (B, T, 4, 4)"] --> DetChk["det(R)=1.0 正交流形驗證"]
    end

    subgraph Compute [Phase 2 & 3: 4D 時空錨定與測地曲率計算]
        Val --> GeoEng["GeodesicCurvatureEngine 測地曲率算子"]
        DetChk --> GeoEng
        GeoEng --> Res["計算幀間時空幾何殘差 e_t"]
        Res --> EMA["EMA 指數移動平均平滑 (α=0.2~0.3)"]
        EMA --> Critic{"平滑殘差 e_t 狀態評估"}
        Critic -- "e_t <= 0.08" --> Smooth["維持流暢時空流形插值 (Damping 1.0x)"]
        Critic -- "0.08 < e_t <= 0.20" --> Damp["注入 1.35x 剛性抗震阻尼 (DampingIntervention)"]
        Critic -- "e_t > 0.20" --> Fallback["連續逃生計數器累計 (AnchorFreeze / FallbackIdentity)"]
        Fallback -- "連續 >= 5~10 幀" --> Reinit["觸發全局重定位 / 冷啟動 (needs_reinit)"]
    end

    subgraph Governance [Phase 4: 治理與審計]
        Smooth --> Out["輸出 4D 錨定特徵張量"]
        Damp --> Out
        Fallback --> Out
        Reinit --> Out
        Out --> ZDR["研究模式: 保留可導梯度 flow / 標記物理指紋"]
    end
```

## 二、動態數值與阻尼狀態轉移圖 (State Machine)

```mermaid
stateDiagram-v2
    [*] --> IngressCheck: 接收 4D 時空流
    IngressCheck --> ManifoldSmooth: 殘差 e_t <= 0.08 (正常平滑)
    IngressCheck --> DampingIntervention: 0.08 < e_t <= 0.20 (阻尼漸入 1.35x)
    IngressCheck --> AnchorFreeze: e_t > 0.20 (發散凍結 / 修正)
    
    DampingIntervention --> ManifoldSmooth: 1.35x 阻尼收斂
    AnchorFreeze --> FallbackIdentity: 觸發前一幀位姿硬錨定
    FallbackIdentity --> GlobalReinit: 連續觸發 >= 5~10 幀
    
    ManifoldSmooth --> [*]: 輸出 4D 特徵
    FallbackIdentity --> [*]: 輸出安全逃生特徵
    GlobalReinit --> IngressCheck: 全局重定位冷啟動完成
```

## 三、系統臨界邊界與防禦矩陣表 (Defense Matrix)

| 階段 (Phase) | 核心指標 | 正常安全閾值 | 異常警戒閾值 | 防禦動作 / 算子反制 | 逃生路徑 (Fallback) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress** | 外參旋轉正交性 | $\|\det(R) - 1.0\| < 1e-4$ | $\|\det(R) - 1.0\| \ge 1e-4$ | SVD 正交極分解投影重構 $U V^T$ | 強制還原至 SO(3) 正交流形 |
| **Phase 2: Staging** | 顯存申請機制 | 靜態池化複用 | 觸發動態 malloc | 強制複用 pre-allocated buffer | 降採樣點雲密度 |
| **Phase 3: Compute** | 幀間時空對極殘差 $e_t$ | $e_t \le 0.08$ rad | $0.08 < e_t \le 0.20$ rad | 啟用 1.35x 剛性阻尼動態平滑 | 軌跡硬錨定凍結 / EMA 平滑抑制 |
| **Phase 3: State** | 連續異常幀數 | $N < 5$ 幀 | $N \ge 5$ 幀 | 連續逃生計數器累計警報 | 標記 `needs_reinit` 觸發冷啟動重定位 |
| **Phase 4: Governance** | 數值穩定性 | 無 NaN / Inf | 偵測到發散 | 軟飽和 Clamp 截斷 | 回退至恆等變換並保留梯度流 |

## 四、工業級設計建議落地原則 (Google AI Studio 三大結論)
1. **殘差度量方式**：採用 Lie 群 $se(3)$ 測地線距離或幾何殘差均方根（RMSE）。
2. **阻尼收斂滯後性**：阻尼搭配 EMA（指數移動平均，$\alpha=0.2\sim 0.3$）或自適應卡爾曼增益更新，防止在臨界區間 $[0.08, 0.20]$ 產生高頻振盪。
3. **連續逃生計數器**：若連續多幀觸發 FallbackIdentity（如累計 $\ge 5\sim 10$ 幀），標記 `needs_reinit` 觸發全局重定位或冷啟動。
