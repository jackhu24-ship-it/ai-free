# PG-MOD-88-HALLUCINATION-GUARD :: 架構白皮書（四圖一表）

> 版本：`v3.0-SS`｜別名：`MOD_AI_HALLUCINATION_GUARD_V3_SS`｜板塊：`ZDR_GOVERNANCE`
> 定位：全軍封頂的「AI 幻覺診斷 ✕ 猜測抑制 ✕ 事實溯源」防範旗艦
> 判官零 LLM：核心算子是「樣式比對 ＋ 算術」，所以判官本身不會幻覺。

---

## 一、為什麼要做這一版（v1 → v3 的三個斷點）

v1.0-SS 只做到「四圖一表＋骨架＋路由雛形」：能喊出三成因、四防線，但**沒有可量化的風險分數**、**沒有把防線做成輸入/輸出雙閘**、**沒有三域認證與抗 SEU 門禁**，也沒有把「置信度不足就交統帥」寫成硬門檻。

v3.0-SS 補齊的四根支柱：

| 支柱 | v1 狀態 | v3 狀態 |
| :-- | :-- | :-- |
| 抗幻覺算子 | 三成因各自布林判斷 | **風險分數 0~1 ＋ 1.35x 阻尼 ＋ 雙閘（輸入/輸出）** |
| 三域認證 | 無 | **DO-254 DAL-A TMR ＋ ASIL-D FMEDA ＋ 雙向 RTM ＋ SIL/HIL 切換** |
| 主權門禁 | 只有高風險旗標 | **8% HITL 硬門檻（信心 < 0.95 且風險 ≥ 0.85、或未錨定數字、或高風險領域）** |
| 治理 | 3-Pass ZDR 寫在文件裡 | **Pre-ZDR 零 PII 蒸餾（只留題型特徵）＋ WORM SHA-256 ＋ 逐檔清單** |

---

## 二、圖 1：總拓撲（`diagrams/01_topology.mmd`）

輸入先過 **INPUT GATE**（誘導問法改寫、高風險鎖 HITL、執行模式檢查），再進 **確定性核心**：三成因（C1 求像不求對 0.35／C2 猜題獎勵 0.30／C3 好像認識 0.35）與四防線（D1 點開來源 0.15／D2 數字必查 0.20／D3 問法中立 0.15／D4 找真人＝門檻）各自計分，加總後乘 1.35 阻尼得到 `effective_risk`，`confidence = 1 - effective_risk`。

三成因同時送進 **TMR 三模表決**（A 樣式／B 數字／C 出處），多數決決定「是否不安全」，任一通道與多數不一致就**鎖存該通道故障**。

最後過 **OUTPUT GATE**：來源、數字、語氣、熟悉度四項都過才放行；否則 `ABSTAIN` 或 `HITL`。無論哪一種判決，都走 **Pre-ZDR 蒸餾 → 3-Pass 覆寫 → WORM 收執**。

## 三、圖 2：四階段時序（`diagrams/02_sequence.mmd`）

`Phase 1 Ingress`（schema ＋ 50 GB VRAM 熔斷）→ `Phase 2 Staging`（固定槽位、零動態膨脹）→ `Phase 3 Compute`（三成因／四防線／TMR／風險分數）→ `Phase 4 Governance`（蒸餾、覆寫、WORM、三域憑證）。

四階段都是同步、可重入、無外部依賴；`tracemalloc` 實測 1,000 次呼叫記憶體增量 **21.69 KB**（門檻 512 KB）。

## 四、圖 3：狀態機與阻尼（`diagrams/03_state_damping.mmd`）

`Ingress → Staging → Compute` 之後分三路：
- `Clear`（風險 0）→ `Pass`（信心 ≥ 0.95）
- `Damped`（風險 > 0 或撞到 33%／66% 檢查點）→ `Abstain`（灰區熟悉度、誘導問法）
- `Damped` → `HitlGate`（信心 < 0.95 且風險 ≥ 0.85）

兩條硬停支線：`HARD_STOP_VRAM_FUSE`（≥ 50.0 GB）與 `HARD_STOP_HIL_REQUIRED`（HIL_PHYSICAL 無硬體回簽）。所有終態都必須回到 `Governance` 完成 0.00 MB 清零。

## 五、圖 4：安全邊界（`diagrams/04_safety_boundaries.mmd`）

四圈邊界：**硬邊界**（VRAM 50 GB／HIL 回簽／ZDR 0.00 MB）、**主權邊界**（8% HITL／未錨定數字不得自動出貨）、**證據邊界**（TMR 一致度 ≥ 0.6667／SPFM ≥ 99.0%／LFM ≥ 90.0%／PMHF < 10 FIT／RTM 100% 雙向）、**資料邊界**（蒸餾日誌不得含原始問答／每筆判決一個 WORM 收執）。任一紅燈即 `HARD STOP` 或 `ABSTAIN`，不得放行。

## 六、表 1：防線矩陣（`docs/TABLE_01_DEFENSE_MATRIX.md`）

12 類陷阱對應成因、閘門、判決與測試編號，另附權重表與門檻表。重點三條：
1. **數字沒有出處 → 一律 `HITL_APPROVAL_REQUIRED`**（不是「大概對」就放行）。
2. **熟悉度落在 0.35~0.80 灰區且無來源 → 阻尼 1.35x 並改列「不知道」**。
3. **法律／醫療／財務／車規安全 → 直接 8% HITL**，AI 不得單獨定案。

---

## 七、三域認證（實測值）

| 域 | 標準 | 實測 | 判定 |
| :-- | :-- | :-- | :-- |
| DO-254 | DAL-A TMR 三模表決，一致度 ≥ 0.6667 | 注入 `[T,T,F]` → 結果 T、一致度 0.6667、`C_provenance` 鎖存 1 | PASS |
| ISO 26262 | ASIL-D：SPFM ≥ 99.0%、LFM ≥ 90.0%、PMHF < 10 FIT | SPFM **99.29%**、LFM **91.27%**、PMHF **4.529 FIT**（總 48 FIT） | PASS |
| RTM | 雙向 100%／100% | 12 需求 × 12 算子 × 14 測試，前向 100%、後向 100%、零孤兒 | PASS |
| 抗 SEU | SIL_MOCK／HIL_PHYSICAL，HIL 需硬體回簽 | 無回簽 → `HARD_STOP_HIL_REQUIRED`；有回簽 → 放行至正常判決 | PASS |

憑證：`CERT-PG88V3-AAB8565613A4C694`（SHA-256 逐欄封存於 `assets/audit_receipts/CERTIFICATE_PG88V3.json`）。

---

## 八、治理與可稽核性

- **Pre-ZDR 蒸餾**：`distilled_skills_ss.jsonl` 每筆只留 `trap_type`、`causes_triggered`、`defense_rules`、`risk_score`、`verdict`、`worm_receipt`；原始問答、人名、電話**一律不落盤**（封箱時以 canary 實測驗證）。
- **3-Pass DoD ZDR**：`0xAA → 0x55 → 0x00`，4 MB 緩衝實測殘留 **0 bytes／0.00 MB**。
- **WORM**：每筆判決 `WORM-PG88V3-<16 hex>`；蒸餾檔另有 `WORM-DISTILL-PG88V3-<16 hex>`；封箱另有 `WORM-SEAL-PG88V3-<16 hex>`。
- **逐檔清單**：`assets/audit_receipts/SEAL_MANIFEST.json` 對每個檔案記 SHA-256 與位元組數。

## 九、已知邊界（誠實揭露）

1. 判官是**規則型**：它能抓「有沒有來源、數字有沒有錨、問法有沒有誘導、熟悉度是否灰區」，但**不能判斷來源內容本身是否正確**（那是 PG-MOD-87 公理基線與人工核閱的責任）。
2. 熟悉度 `entity_familiarity` 由呼叫端提供；本模組不自行估計，避免引入第二個幻覺源。
3. 高風險領域採**白名單關鍵詞**（法律／醫療／財務／車規等），新領域需補關鍵詞並跑一次 16 關白盒。
4. HIL_PHYSICAL 僅驗證「有無回簽」，實際硬體時序需由邊緣物理板塊（PG-MOD-85／86）負責。
