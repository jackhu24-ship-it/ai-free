# PHANToM GRID :: 四大進階戰略模組頂層架構白皮書 (Spec-First Architecture)
## 文件代號: SPEC-QUAD-ADVANCED-2026

### 模組 1: 幾何一致性神經外觀渲染器 (Neural Appearance & Epipolar Consistency Renderer)
- **架構定位**: 4D 時空幾何錨定的直接下游模組。
- **核心職責**: 接收 4D 剛體位姿與測地曲率特徵，進行多視角光度/神經場特徵渲染。實作跨視角對極一致性損失 ($L_{\text{epipolar}}$) 與陰影/高光物理守恆約束。
- **數學契約**:
  $$L_{\text{epipolar}} = \frac{1}{|V|} \sum_{(i, j) \in V} \| I_i - \mathcal{W}_{j \to i}(I_j; R_{ij}, t_{ij}) \|_1 + \lambda_{\text{geo}} \| x_j^T F x_i \|$$
- **工程邊界**: 支援 Triton/PyTorch 動態 Tiling，Peak VRAM 控制，中介張量 ZDR 歸零。

```mermaid
graph TD
    RigidPose["4D 幾何模組 (剛體位姿 R, t)"] --> RaySampler["Triton 射線採樣核 (Ray Sampler)"]
    CurvatureFeat["S3 測地曲率特徵"] --> NeuralField["神經場特徵提取 (Feature Grid)"]
    RaySampler --> VolRender["動態平鋪體積渲染 (Tiled Volume Renderer)"]
    NeuralField --> VolRender
    VolRender --> EpipolarLoss["跨視角對極光度損失 (Epipolar Loss)"]
    VolRender --> PhysicsConserve["高光/陰影物理守恆約束"]
    EpipolarLoss --> OutputFrames["高保真神經外觀幀"]
    PhysicsConserve --> OutputFrames
```

---

### 模組 2: 多卡 NCCL 雙流非同步排程管線 (Multi-GPU Dual-Stream Pipeline Scheduler)
- **架構定位**: 分散式通訊與底層調度基礎設施。
- **核心職責**: 幾何錨定運算與生成擴散步 (DiT Step) 異步重疊 (Overlap)。Non-Default Stream + NCCL Ring AllReduce + 雙流事件握手。
- **通訊遮蔽指標**: 通訊遮蔽率 $> 85\%$，跨卡死鎖偵測，VRAMGuard 跨節點集體熔斷。

```mermaid
sequenceDiagram
    participant StreamA as Stream A (幾何錨定 / Staging)
    participant StreamB as Stream B (DiT 生成步 / NCCL Ring)
    participant Guard as VRAMGuard 跨節點哨兵
    
    StreamA->>StreamA: 執行 4D 測地曲率與外參計算
    StreamA->>StreamB: Event A Record (無阻塞片上記錄)
    StreamB->>StreamB: Stream B wait Event A
    par 計算與通訊重疊
        StreamA->>StreamA: 下一幀特徵預提取 (Pinned Host)
        StreamB->>StreamB: NCCL Ring AllReduce (跨卡權重同調)
    end
    Guard->>Guard: 輪詢全卡顯存 (若 > 90% 廣播集體熔斷)
    StreamB->>StreamA: Event B Record (同步交付)
```

---

### 模組 3: 動態物理批判 Agent 與自適應阻尼仲裁器 (Dynamic Critic & Damping Arbiter)
- **架構定位**: 全域治理與質量監督層 (Phase 4 深度拓展)。
- **核心職責**: 評估去噪過程時間抖動、語意漂移與物理穿透。輸出批判評分 $C \in [0, 1]$，自適應調節阻尼 $\lambda \in [1.0, 2.0]$。
- **工程要求**: 評估延遲 $< 3\text{ms}$，平滑阻尼過渡，發散強制中斷。

```mermaid
stateDiagram-v2
    [*] --> IngressDenoiseStep
    IngressDenoiseStep --> CriticEvaluation: 去噪特徵輸入
    CriticEvaluation --> NormalStep: Critic Score < 0.2 (平滑)
    CriticEvaluation --> DampedStep: 0.2 <= Critic Score <= 0.7 (啟用阻尼 1.0x~2.0x)
    CriticEvaluation --> EmergencyBrake: Critic Score > 0.7 或穿透發散
    NormalStep --> [*]
    DampedStep --> [*]
    EmergencyBrake --> FallbackQuarantine: 觸發熔斷隔離
```

---

### 模組 4: 零日銷毀 (ZDR) 分散式審計與安全隔離箱 (ZDR Distributed Audit Sandbox)
- **架構定位**: 極限安全與可信硬體保證層。
- **核心職責**: 跨節點生命週期終結廣播，跨卡 `.zero_()` 就地物理抹除，弱引用清空確證，SHA-256 + Ed25519 存證審計。

```mermaid
graph LR
    MasterNode["主控節點 (Orchestrator)"] -->|廣播 ZDR 終結信號| Node0["Worker GPU 0"]
    MasterNode -->|廣播 ZDR 終結信號| Node1["Worker GPU 1"]
    subgraph Shredder_Audit["跨節點銷毀審計"]
        Node0 --> Zero0["显存 zero_() 物理抹除"]
        Node1 --> Zero1["显存 zero_() 物理抹除"]
        Zero0 --> Audit0["weakref 確證 + SHA256 存證"]
        Zero1 --> Audit1["weakref 確證 + SHA256 存證"]
    end
    Audit0 --> Ledger["分散式審計不可篡改存證單"]
    Audit1 --> Ledger
```

---

### 全生命週期驗收結案矩陣 (Exit Gate Matrix)
| 模組 | 核心指標 | 門檻值 | 驗收方式 |
|---|---|---|---|
| 模組 1: 神經渲染器 | 跨視角幾何投影誤差 | $< 0.05$ | 光度與對極誤差單元驗證 |
| 模組 2: 多卡雙流排程 | 通訊遮蔽率與事件延遲 | 遮蔽率 $> 85\%$, 握手 $< 5\mu\text{s}$ | 非同步事件交疊壓測 |
| 模組 3: 動態批判仲裁器 | 評估延遲與阻尼係數 | 延遲 $< 3\text{ms}$, 阻尼 $\lambda \in [1.0, 2.0]$ | 混沌抖動注入攔截驗證 |
| 模組 4: 分散式 ZDR 隔離箱 | 殘留指針與密碼存證 | 弱引用全空 (ref is None), SHA-256 匹配 | 跨節點銷毀審計存證驗證 |
