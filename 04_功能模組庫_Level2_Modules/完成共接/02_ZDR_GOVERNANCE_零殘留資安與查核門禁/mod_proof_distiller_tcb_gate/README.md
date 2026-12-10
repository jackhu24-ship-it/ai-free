# PG-MOD-87-PROOF-DISTILLER (`MOD_PROOF_DISTILLER_TCB_GATE`)

> **Neuro-Symbolic TCB Proof Distiller & 8% Sovereign Audit Gate (v1.0-SS)**
> **去蕪存菁設計**：將「神經生成 92% × 極小確定性內核 (TCB) 驗證 × 人類 8% 主權紅線閘門」收斂為單一零依賴、可逐行審計的雙軌門禁模組，不造重複空殼、不依賴幽靈外部模組。

## 核心雙軌架構
- **Track B — 極小化可信計算基 (`src/kernels/tcb_proof_kernel.py`)**：
  1. **公理基線 SHA-256 鎖死**：防範 AI 偷換命題定義（Definition Drift）。
  2. **公理指紋白名單 ＋ 禁詞硬攔截**：解析 `#print axioms` 與禁用關鍵字（`sorry`、`admit`、`axiom`、`unsafe`、`eval` 等），攔截公理偷渡（Axiom Smuggling）。
  3. **證明依賴 DAG 拓撲排序與環路偵測**：防範無限遞迴作弊（Termination Check），並將長篇機械推導壓縮萃取為 Top-K 關鍵引理（Key Lemmas）。
  4. **失敗型別合約前置門禁（Curry-Howard Engineering Gate）**：在放行 AI 實作前確定性校驗必填欄位型別與數值不變量。
  5. **安全紅線**：50.0 GB VRAM 硬熔斷、1.35x 剛性阻尼、真實 3-Pass DoD ZDR（`0xAA -> 0x55 -> 0x00`，`0.00 MB` 殘留）。
- **Track A — 四階段狀態機外殼 (`src/engine/runner.py`)**：
  - 將驗證結果投影為 **3 盒結構化決策簡報**，信心 `< 0.95` 或觸發任一紅線即強制鎖死 `HITL_APPROVAL_REQUIRED_8PCT_GATE`，並執行 Pre-ZDR 零個資規律蒸餾與 WORM SHA-256 存證。

## 快速執行與驗證
```powershell
python tests/test_closure.py
python tests/run_test_task.py
```
