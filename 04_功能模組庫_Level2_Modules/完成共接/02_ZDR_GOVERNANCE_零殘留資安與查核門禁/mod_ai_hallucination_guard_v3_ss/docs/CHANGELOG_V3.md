# CHANGELOG :: PG-MOD-88-HALLUCINATION-GUARD

## v3.0-SS（2026-12-06）— 全軍封頂旗艦版

### 新增：抗幻覺算子再深化
- 風險分數 `risk_score`（0~1）＝ 三成因權重（0.35／0.30／0.35）＋ 三防線權重（0.15／0.20／0.15）加總上限 1.0。
- `1.35x` 阻尼只套一次（不疊乘）：`effective_risk = min(1, risk * 1.35)`，`confidence = 1 - effective_risk`。
- **雙閘**：`dual_gate.input`（問法中立／高風險／執行模式）與 `dual_gate.output`（來源／數字／語氣／熟悉度），兩邊都可獨立判 `blocked`。
- 新增 `trap_type` 分類：`CERTAINTY_WITHOUT_SOURCE` / `UNANCHORED_NUMERIC` / `GRAY_FAMILIARITY` / `LEADING_PROMPT` / `HIGH_STAKES_DOMAIN` / `GUESS_OVER_ABSTAIN` / `VRAM_OVERLOAD` / `HIL_ACK_MISSING`。

### 新增：SS 級四大硬核支柱
1. **Pre-ZDR 脫敏蒸餾**：`distilled_skills_ss.jsonl` 只寫題型特徵＋防範規則，明文禁止 `prompt` / `candidate_output` / `entity` 等欄位；封箱時以 canary 實測（`PII-CANARY-…` 不得出現）。
2. **三域認證**：DO-254 DAL-A `TMR_TRIPLE_REDUNDANT_VOTE`（一致度 ≥ 0.6667、通道故障鎖存）、ISO 26262 ASIL-D FMEDA（SPFM 99.29%／LFM 91.27%／PMHF 4.529 FIT）、雙向 RTM（12 需求／12 算子／14 測試，100%／100%）。
3. **抗 SEU 門禁**：`SIL_MOCK`（預設）與 `HIL_PHYSICAL`（無硬體回簽即 `HARD_STOP_HIL_REQUIRED`）。
4. **8% 統帥主權硬門禁**：高風險領域、未錨定數字、或「信心 < 0.95 且風險 ≥ 0.85」→ 一律 `HITL_APPROVAL_REQUIRED`。

### 變更
- 版本字串：`v1.0-SS` → `v3.0-SS`；別名：`MOD_AI_HALLUCINATION_GUARD_SS` → `MOD_AI_HALLUCINATION_GUARD_V3_SS`（舊別名保留為 `legacy_alias`）。
- 模組番號維持 `PG-MOD-88`（升版不升番，不造雙胞胎）。
- `HITL_APPROVAL_REQUIRED` 取代 v1 的 `HITL_HUMAN_EXPERT_REQUIRED_8PCT_GATE`（語意相同，名稱對齊統帥門禁）。
- 白盒門檻：8 關 → **16 關**（新增 TMR／FMEDA／RTM／HIL 四關，原 8 關全部保留）。
- 黑盒：12 陷阱 ＋ 1,000 次混沌（500 乾淨 + 500 對抗），記憶體增量 < 512 KB。

### 實測數據（本輪封箱）
| 項目 | 值 |
| :-- | :-- |
| 白盒 | 16/16 PASS |
| 黑盒 | 12/12 陷阱全捉（100%） |
| 混沌 1,000 次 | 851.81 ms（0.8518 ms/op） |
| 記憶體增量 | 21.69 KB（門檻 512 KB） |
| 3-Pass ZDR | 0 bytes / 0.00 MB |
| 憑證 | `CERT-PG88V3-AAB8565613A4C694` |
| 封面 | 1920×1080（Rule 65，80% 標題安全區） |

## v1.0-SS（2026-12-06）— 初版
- 三成因（求像不求對／猜題獎勵／好像認識灰區 0.35~0.80）＋ 四防線（點開來源／數字必查／問法中立／找真人）。
- 50 GB VRAM 熔斷、1.35x 阻尼、33%／66% 檢查點、3-Pass ZDR、WORM 收執。
- 四圖一表、骨架目錄、路由雛形。
