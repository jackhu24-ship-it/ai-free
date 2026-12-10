# PHANToM Grid 雙軌研發與產線模式工程規章（Dual-Track Operation Statutes）

本規章隸屬於《PHANToM Grid 系統工程法典》第一號補充規程，適用於全體辦公室（一辦治理、二辦排程、三辦神經算子）、外部工兵與頂層大腦。未經霸丸總指揮官雙邊多簽審查，不得任意更動。

---

## 規章一：研發模式規範（Research / Lab Mode Statutes）——「攻」

### 1. 定位與宗旨
* **職責**：專注於新技術突破、數學公式推導、Loss 損失函數設計、網路層架構探索與演算法可行性驗證。
* **核心哲學**：**容許非致命抖動，消除束縛，保留探索自由。** 不讓嚴苛的防禦合約在初期扼殺新演算法靈感。

### 2. 行為守則與權限開放
* **合約放寬**：暫時放寬 Ingress 幾何哨兵的強制攔截（允許測試非流形數據或漂移容差）。關閉主動報錯中斷機制，允許探索極端數值條件下的神經網路自適應表現。
* **保留梯度與特徵（嚴禁 ZDR 原地銷毀）**：嚴禁在反向傳播前調用 `.detach().zero_()` 抹除中間張量。完整保留反向傳播（Backward Pass）計算鏈路、Attention Map 特徵圖與除錯 Log，供可視化與收斂分析。
* **實測真實極限指標（反哺白皮書）**：研發模式的一大核心任務，是在極限旋轉或混沌輸入下測出「真實漂移數據」（例如實測測地曲率 $\kappa$ 漂移極限值）。實測出的數據作為「四圖一表」中一表（防禦矩陣表）的科學依據，嚴禁憑空捏造容差。

### 3. 目錄歸放與輸出
* 研發模式下的實驗算子暫存於 `src/models/` 或沙盒測試檔案。
* 開工產出的規格草案與分析白皮書一律存於 `docs/spec/`，任務規格設定存於 `configs/task_spec.yaml`。

---

## 規章二：產線/生產模式規範（Production Mode Statutes）——「守」

### 1. 定位與宗旨
* **職責**：專注於高可用推論、高併發調度、極致吞吐量與零崩潰交付。
* **核心哲學**：**絕對確定性、零意外、零顯存洩漏。** 以軍規級裝甲保護系統主幹，拒絕一切奇異點與發散。

### 2. 四大鋼鐵防線（缺一不可，前置 Phase 0 就緒）
任何演算法進入產線模式，必須完整穿戴 Phase 0 至 Phase 4 全階裝甲：
* **Phase 0: Bootstrap (環境對齊)**：透過 `phantom 2`（或 `install_brain_bridge.ps1`）完成 PyTorch、CUDA 與 Google GenAI SDK 依賴校驗，環境指紋未對齊不得載入算子。
* **Phase 1: Ingress (剛體合約)**：相機旋轉矩陣必須嚴格滿足 $\det(R) = 1.0 \pm 10^{-4}$，四元數模長 $\Vert q\Vert = 1.0 \pm 10^{-5}$。嚴禁任何 NaN、Inf 接入，違規直接拋出異常並阻斷。
* **Phase 2: Staging (顯存靜態池化)**：去噪主迴圈內嚴禁執行動態 `cudaMalloc`（Zero-Allocation 零動態配置）。強制複用預分配靜態緩衝池，消除記憶體碎片化。
* **Phase 3: Compute (阻尼平滑與 50GB 熔斷)**：當幀間測地曲率 $\kappa > 0.08$ 時，強制介入 1.35x 剛性抗震阻尼，抑制潛變量梯度塌陷。GPU 顯存水位觸及 50.0 GB 時，VRAMGuard 立即跳閘熔斷（`CIRCUIT_BREAKER_TRIPPED`），杜絕 OOM 崩潰。
* **Phase 4: Governance (ZDR 物理銷毀與 SHA-256 存證)**：計算完畢後，中介張量必須調用 `.detach().zero_()` 原地物理清零，殘留絕對值必須檢驗為嚴格的 0.0。第一辦公室簽發 64-hex SHA-256 狀態指紋，寫入 `logs/audit/` 日誌存證。

---

## 規章三：雙軌切換與晉級流水線（Transition Pipeline）

任何新技術、新模組從構思到投入產線，必須依序跑完以下五大標準步驟，嚴禁跳步：

```plaintext
┌──────────────────────────────────────────────────────────────┐
│ 步驟 1：大腦藍圖拆解 (Spec-First / Rule 27)                   │
│ 執行 phantom 3 連線頂層 Gemini 大腦，產出四圖一表規格草案       │
└──────────────────────────────┬───────────────────────────────┘
                               │
                               ▼
┌──────────────────────────────────────────────────────────────┐
│ 步驟 2：切入「研發模式」(攻)                                   │
│ 放寬熔斷、保留梯度與 Log，大膽探索數學算子與矩陣實作           │
│ 實測出真實漂移閥值極限                                         │
└──────────────────────────────┬───────────────────────────────┘
                               │
                               ▼
┌──────────────────────────────────────────────────────────────┐
│ 步驟 3：反哺規格並披掛產線裝甲 (守)                            │
│ 回填實測漂移極限至 docs/spec/ 一表與 configs/task_spec.yaml   │
│ 封閉除錯通道，裝配 Phase 1~4 哨兵與 ZDR 原地銷毀算子           │
└──────────────────────────────┬───────────────────────────────┘
                               │
                               ▼
┌──────────────────────────────────────────────────────────────┐
│ 步驟 4：四大單元任務閉環驗收 (All-Green Verification)          │
│ 執行 phantom 6 (單元測試) 與 phantom 5 (ZDR 審計)              │
│ 必須 100% 全數通過，印出 [ ALL TASKS PASSED - PRODUCTION READY ]│
└──────────────────────────────┬───────────────────────────────┘
                               │
                               ▼
┌──────────────────────────────────────────────────────────────┐
│ 步驟 5：三位一體 Git 凍結提交                                  │
│ git add src/ tests/ configs/ docs/                           │
│ git commit -n -m "feat(<module>): implement <name> [PROD]"   │
└──────────────────────────────────────────────────────────────┘
```

---

## 規章四：代碼實作標準範式（Standard Code Paradigm）

全系統算子類別應支援標準雙軌模式切換（支援參數注入與 `PHANTOM_MODE` 環境變數動態覆寫）：

```python
import os
import torch

class PhantomOperator:
    def __init__(self, mode: str = None):
        # 優先讀取環境變數，無設定則採用預設產線模式
        env_mode = os.environ.get("PHANTOM_MODE", "production").lower()
        self.mode = mode.lower() if mode else env_mode
        assert self.mode in ["research", "production"], f"未知模式: {self.mode}"

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        if self.mode == "research":
            # 【研發模式 - 攻】：保留計算圖梯度、允許非流形容差探測
            return self._compute_research(x)
        else:
            # 【產線模式 - 守】：嚴格執行 Phase 1~4 合約保護與 ZDR 銷毀
            return self._compute_production(x)

    def _compute_research(self, x: torch.Tensor) -> torch.Tensor:
        # 允許梯度回傳與調試記錄
        out = x * 1.35
        return out

    def _compute_production(self, x: torch.Tensor) -> torch.Tensor:
        # 1. Phase 1: Ingress 檢驗
        if torch.isnan(x).any() or torch.isinf(x).any():
            raise ValueError("[CONTRACT_BREACH] Ingress: 檢測到 NaN/Inf 張量！")
        
        # 2. Phase 2 & 3: 池化運算與阻尼
        temp = x.clone()
        out = temp * 1.35
        
        # 3. Phase 4: ZDR 物理銷毀中介張量
        temp.detach().zero_()
        assert temp.abs().max().item() == 0.0, "[ZDR_LEAK] 記憶體銷毀未通過！"
        return out
```

---

## 規章五：罰則與阻斷機制
1. **違規送審阻斷**：任何未經「步驟 4 全綠驗收」或代碼中仍殘留研發模式除錯後門者，一律禁止 Commit，指揮所拒絕接收。
2. **記憶體洩漏極刑**：產線推論中若檢測到動態 `cudaMalloc` 導致顯存膨脹或 ZDR 殘留量 $> 0.0$，系統將主動熔斷並對該模組發出紅燈警告。
