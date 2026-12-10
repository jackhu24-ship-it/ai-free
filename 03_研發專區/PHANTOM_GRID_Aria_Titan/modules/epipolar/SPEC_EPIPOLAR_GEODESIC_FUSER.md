# PHANTOM GRID :: 頂層架構白皮書與規格書 (Spec Sheet)
## 模組 B：Phantom_Epipolar_Geodesic_Fuser（對極幾何與測地曲率融合算子）

---

### 一、頂層架構白皮書先行 ——「四圖一表」

#### 圖一：系統總體架構與拓撲圖 (graph TD)
```mermaid
graph TD
    IngressStream["Phase 1: Ingress Dual-Pointcloud Stream (雙目特徵點對 & 黎曼流形點雲)"] -->|解耦預處理| Normalizer["Phase 2: Hartley 歸一化座標轉換器 (Hartley Pre-Conditioner)"]
    
    subgraph Fusion_Core["對極幾何與測地曲率極限融合中樞 (Epipolar-Geodesic Core)"]
        Normalizer -->|特徵射線對應| EpipolarEngine["幾何路徑 A: Sampson 對極幾何殘差計算器 (Sampson Distance Metric)"]
        Normalizer -->|度量張量展開| GeodesicEngine["流形路徑 B: 黎曼流形局部測地曲率估計器 (Geodesic Curvature κg)"]
        
        EpipolarEngine -->|J_sampson 雅可比矩陣| DampedOptimizer["Phase 3: 自適應阻尼動態融合優化器 (Levenberg-Marquardt Damped Fuser)"]
        GeodesicEngine -->|J_geodesic 測地梯度| DampedOptimizer
        
        DampedOptimizer -->|更新增量 Δp| NumericalGuard["數值防護中樞: NaN/Inf 熔斷監控 & 梯度範數裁剪 (Gradient Norm Clipping)"]
        NumericalGuard -->|迭代步進| SVDProjector["SVD 奇異值秩-2 截斷約束器 (Rank-2 Enforcer: det(F)=0)"]
    end
    
    SVDProjector -->|收斂或最大迭代| Phase4Gov["Phase 4: Governance 回收管線與幾何一致性審計"]
    Phase4Gov -->|反饋動態阻尼係數 λ| DampedOptimizer
    Phase4Gov -->|融合基礎矩陣 & 幾何存證| EgressQueue["Egress Queue / 實時遙測看板 & 下游 DvP / SRE 引擎"]
```

#### 圖二：全生命週期時序互動流向圖 (sequenceDiagram)
```mermaid
sequenceDiagram
    autonumber
    actor Pipeline as 任務調度器 (Master Pipeline)
    participant PreCond as 歸一化前處理器 (Hartley Normalizer)
    participant EpiEngine as 對極幾何引擎 (Sampson Evaluator)
    participant GeoEngine as 測地曲率引擎 (Geodesic Estimator)
    participant OptCore as 自適應阻尼優化器 (Damped LM Optimizer)
    participant SVDGuard as 數值防衛與 SVD 投影 (SVD Rank-2 Guard)
    participant Egress as 治理與輸出中樞 (Governance & Egress)

    Pipeline->>PreCond: 傳入 pts1, pts2 [N, 3] 與流形坐標 [N, 3]
    PreCond-->>EpiEngine: 交付等方歸一化點對 (Centered & Scaled)
    PreCond-->>GeoEngine: 交付黎曼度量張量 g_ij 與聯絡係數
    
    loop 阻尼迭代優化 (Iterative Damped Loop: 1..MaxIters)
        EpiEngine->>OptCore: 計算 Sampson 一階幾何殘差 d_sampson
        GeoEngine->>OptCore: 計算測地曲率偏差 ||κg - κ0||^2
        OptCore->>OptCore: 動態阻尼合成: (J^T J + λ I) Δp = -J^T r
        OptCore->>SVDGuard: 提交候選基礎矩陣 F_candidate
        SVDGuard->>SVDGuard: 執行 SVD 分解: F = U diag(σ1, σ2, 0) V^T
        SVDGuard-->>OptCore: 返回嚴格秩-2 基礎矩陣 F_projected
        OptCore->>OptCore: 評估殘差變化率 ΔL，自適應動態調節阻尼因子 λ
    end

    OptCore->>Egress: 輸出精細化基礎矩陣 F、殘差統計與測地曲率
    Egress->>Pipeline: 零拷貝返還結果張量與狀態碼 (FUSER_CONVERGED_SUCCESS)
```

#### 圖三：動態數值與阻尼狀態轉移圖 (stateDiagram-v2)
```mermaid
stateDiagram-v2
    [*] --> READY: 初始化融合算子架構 (預設 λ=0.01, MaxIter=20)
    READY --> PRECONDITIONING: 接收批次特徵點對 (Batch N ≥ 8)
    
    PRECONDITIONING --> DUAL_EVAL: Hartley 座標等方化與黎曼切空間映射
    DUAL_EVAL --> DAMPED_SOLVE: 並行計算 Sampson 殘差與測地曲率
    
    DAMPED_SOLVE --> SVD_PROJECTION: 解算阻尼正則化增量方程 (J^T J + λ I)
    SVD_PROJECTION --> EVAL_CONVERGENCE: 強制約束 det(F)=0 截斷奇異值 σ3
    
    EVAL_CONVERGENCE --> RESIDUAL_DECREASED: 殘差下降 (優化成功，收斂加速)
    RESIDUAL_DECREASED --> DAMPING_DECAY: 衰減阻尼因子 λ = λ / ν
    
    EVAL_CONVERGENCE --> RESIDUAL_INCREASED: 殘差上升 (幾何扭曲/數值病態)
    RESIDUAL_INCREASED --> DAMPING_BOOST: 提升阻尼因子 λ = λ * ν
    
    DAMPING_DECAY --> EVAL_CONVERGENCE: 下一輪迭代
    DAMPING_BOOST --> EVAL_CONVERGENCE: 重新解算步長
    
    EVAL_CONVERGENCE --> CONVERGED_EXIT: 梯度範數 < 1e-6 或 達到最大迭代
    EVAL_CONVERGENCE --> SINGULAR_CIRCUIT_BREAK: 條件數 > 1e7 或 出現 NaN/Inf
    
    SINGULAR_CIRCUIT_BREAK --> FALLBACK_PSEUDO_INVERSE: 觸發偽逆正則化逃生通道
    FALLBACK_PSEUDO_INVERSE --> CONVERGED_EXIT: 標記 FUSER_DEGENERACY_CONTAINED
    
    CONVERGED_EXIT --> READY: 輸出精煉張量，重置內部狀態
```

#### 圖四：安全邊界、顯存熔斷與幾何防護隔離圖 (graph LR)
```mermaid
graph LR
    subgraph Thresholds["算子核心臨界邊界"]
        T1["Sampson 一階殘差門檻: d_sampson ≤ 1.50 px"]
        T2["測地曲率擾動上界: |κg| ≤ 5.00 rad/m"]
        T3["基礎矩陣條件數: cond(F) ≤ 1.0e+6"]
        T4["單批次算子延遲: T_fuse ≤ 2.00 ms (VRAM ≤ 85%)"]
    end
    
    subgraph Enforcement["防護、約束與熔斷單元"]
        T1 -->|殘差離群| HuberRobustLoss["Huber 魯棒損失加權 & 離群點抑制"]
        T2 -->|曲率發散| GeodesicDamping["流形曲率阻尼飽和器 (Damping Clamp)"]
        T3 -->|奇異病態| SVDRank2Enforcer["SVD 秩-2 投影與奇異值比例收縮"]
        T4 -->|耗時/顯存超標| HardwareCircuitBreaker["50ms 硬超時熔斷 & CPU 向量化逃生"]
    end
```

#### 表一：系統資源調配、臨界邊界與防禦矩陣表
| 階段 (Phase) | 核心監控指標 | 正常規格 (Normal Spec) | 自動防護動作 (Auto Defense) | Fallback 逃生路徑 |
|---|---|---|---|---|
| **Phase 1: Ingress & Pre-Condition** | 點對數量 $N$ 與座標分佈尺度 | $N \ge 8$，座標尺度均方根 $\sqrt{2}$ | 自動 Hartley 等方歸一化轉換 | 點數不足時補充虛擬正交基錨點 |
| **Phase 2: Dual Geometry Eval** | Sampson 殘差與測地曲率 $\kappa_g$ | $d_{\text{sampson}} \le 1.5\text{ px}$，$|\kappa_g| \le 5.0$ | Huber 魯棒損失加權裁剪 | 異常值降權至 $10^{-4}$ 邊緣化 |
| **Phase 3: Damped Fusion Solve** | 阻尼因子 $\lambda$ 與法方程矩陣條件數 | $\lambda \in [10^{-5}, 10^{3}]$，$\text{cond}(A) \le 10^6$ | 動態縮放 $\lambda = \lambda \cdot \nu$ 正則化 | 啟用 Tikhonov 正則化偽逆解法 |
| **Phase 4: SVD Rank-2 Enforce** | 奇異值 $\sigma_3$ 與行列式值 $\det(F)$ | $\sigma_3 \equiv 0$，$|\det(F)| < 10^{-12}$ | 強制置零最小奇異值 $\sigma_3 = 0$ | 奇異值退化時採用退化本質矩陣代償 |
| **Phase 5: Governance & Egress** | 端到端執行延遲與顯存水位 | 延遲 $\le 2.0\text{ ms}$，顯存使用率 $\le 85\%$ | 釋放中間雅可比緩存張量 | 平滑退化至 CPU NumPy 向量化融合 |

---

### 二、規格合約 (Specification Contract)
- **模組名稱**：`Phantom_Epipolar_Geodesic_Fuser`
- **所屬領域**：對極幾何拘束優化、黎曼流形測地曲率度量、自適應動態阻尼融合與數值穩定硬體加速中樞 (Epipolar-Geodesic Fusion & Manifold Optimization Core)
- **核心數學推導依據**：
  1. **Sampson 幾何殘差方程式**：
     $$d_{\text{sampson}}(x_i, x'_i; F) = \frac{(x_i'^T F x_i)^2}{(F x_i)_1^2 + (F x_i)_2^2 + (F^T x_i')_1^2 + (F^T x_i')_2^2}$$
  2. **黎曼測地曲率正則化項**：
     $$\Omega_{\text{geodesic}}(p) = \frac{1}{N} \sum_{i=1}^N \left( \kappa_g(p_i) - \kappa_0 \right)^2, \quad \kappa_g = \|\nabla_{\dot{\gamma}} \dot{\gamma}\|_g$$
  3. **動態阻尼融合目標函數**：
     $$\min_{F} \mathcal{L}_{\text{fuse}}(F) = \sum_{i=1}^N d_{\text{sampson}}(x_i, x'_i; F) + \beta \cdot \Omega_{\text{geodesic}}(F) + \lambda \cdot \|F - F_0\|_F^2$$
  4. **嚴格秩-2 約束**：
     $$\text{rank}(F) = 2 \iff \det(F) = 0, \quad F \leftarrow U \operatorname{diag}(\sigma_1, \sigma_2, 0) V^T$$

- **核心輸入協定 (Input Contract)**：
  - `pts1`: 第一視角特徵點座標 (`np.ndarray` 或 `torch.Tensor`, 形狀 `[N, 2]` 或 `[N, 3]`)
  - `pts2`: 第二視角特徵點座標 (`np.ndarray` 或 `torch.Tensor`, 形狀 `[N, 2]` 或 `[N, 3]`)
  - `F_init`: 初始估計基礎矩陣 (`[3, 3]`, 可為 None 自動使用 8 點法初始化)
  - `manifold_coords`: 黎曼度量空間點雲對應座標 (`[N, 3]`)
  - `damping`: 初始阻尼因子 $\lambda_0$ (浮點數，預設 `0.01`)
  - `max_iters`: 阻尼優化最大迭代數 (整數，預設 `15`)
  - `tolerance`: 收斂容忍度 (浮點數，預設 `1e-6`)

- **核心輸出協定 (Output Contract)**：
  - `status`: `"FUSER_CONVERGED_SUCCESS"` 或 `"FUSER_DEGENERACY_CONTAINED"`
  - `fused_F`: 嚴格秩-2 基礎矩陣 (`[3, 3]`)
  - `sampson_residual_mean`: 終態平均 Sampson 誤差 (像素)
  - `geodesic_curvature_mean`: 終態平均測地曲率 (rad/m)
  - `damping_factor`: 最終自適應阻尼係數 $\lambda$
  - `iterations_completed`: 實際收斂迭代次數
  - `latency_ms`: 算子端到端耗時 (毫秒)
  - `svd_rank2_enforced`: 布林值確認最小奇異值已嚴格截斷為 0
  - `zero_divergence_verified`: 數值未發散審計旗標 (無 NaN/Inf)
