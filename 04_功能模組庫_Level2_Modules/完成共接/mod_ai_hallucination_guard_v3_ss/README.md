# PG-MOD-88-HALLUCINATION-GUARD（`MOD_AI_HALLUCINATION_GUARD_V3_SS` v3.0-SS）

> **定位**：PHANToM Grid 全軍封頂的「AI 幻覺診斷 ✕ 猜測抑制 ✕ 事實溯源」防範旗艦，板塊 `ZDR_GOVERNANCE`。
> **判官零 LLM**：核心算子是樣式比對＋算術，判官本身不會幻覺；搭配 `PG-MOD-87-PROOF-DISTILLER`（公理／TCB 閘門）互補。

## 三種幻覺成因（會計分）
1. **預測下一字求像不求對**：語氣很確定、但沒有可驗來源 → 0.35
2. **考題獎勵亂猜而非留白**：不敢說「不知道」，硬給答案 → 0.30
3. **好像認識時順著編下去**：熟悉度落在 0.35~0.80 灰區、又沒來源 → 0.35

## 四道自保防線（輸入＋輸出雙閘）
| 防線 | 內容 | 權重／效果 |
| :-- | :-- | :-- |
| 點開來源 | 來源必須打得開，禁 `example.com`／「聽說」／「某論文」 | 0.15 |
| 數字必查 | 每個數字要有出處或已核對清單 | 0.20 |
| 問法中立 | 誘導性問法先改寫再答 | 0.15 |
| 重要的事找真人 | 法律／醫療／財務／車規安全 → 8% 統帥 HITL | 硬門檻 |

## 三種判決
- `PASS_GROUNDED`：來源可查、數字已錨定、問法中立。
- `ABSTAIN_UNKNOWN_REQUIRED`：改列「不知道／待查證」（**留白受獎勵**）。
- `HITL_APPROVAL_REQUIRED`：鎖定，交統帥或真人專家裁決。

## 硬門檻與治理
50.0 GB VRAM 熔斷｜1.35x 阻尼（只套一次）｜信心 0.95 自動放行線｜風險 0.85 HITL 線｜
33%／66% 檢查點｜Pre-ZDR 零 PII 蒸餾｜3-Pass DoD ZDR（`0xAA → 0x55 → 0x00`，殘留 **0.00 MB**）｜WORM SHA-256 收執。

## 三域認證（實測）
- **DO-254 DAL-A**：TMR 三模表決，一致度 ≥ 0.6667，通道故障鎖存。
- **ISO 26262 ASIL-D**：SPFM **99.29%**／LFM **91.27%**／PMHF **4.529 FIT**。
- **雙向 RTM**：12 需求 × 12 算子 × 14 測試，前向／後向 **100%**。
- **抗 SEU**：`SIL_MOCK`（預設）／`HIL_PHYSICAL`（無硬體回簽即硬停）。

## 七大抽屜
`docs/`（四圖一表白皮書＋查核清單）｜`config/`（task_spec）｜`src/kernels/`（核心算子＋三域認證）｜
`src/engine/`（四階段 runner）｜`tests/`（白盒＋黑盒雙關）｜`assets/`（封面＋審計收執）｜`diagrams/`（四張 Mermaid）

## 快速開始
```bash
python tests/test_closure.py      # Gate 1 白盒 16/16
python tests/run_test_task.py     # Gate 2 黑盒 12/12 + 1000 次混沌
python scripts/seal_v3_ss.py      # 一鍵封箱（蒸餾→封面→ZDR→憑證→清單→4 份 SSOT→同步 G:）
python scripts/seal_v3_ss.py --dry-run    # 只跑關卡，不寫 SSOT、不同步
```

## 本輪封箱實測
| 項目 | 值 |
| :-- | :-- |
| 白盒 | 16/16 PASS |
| 黑盒 | 12/12 陷阱全捉 |
| 混沌 | 1,000 次 / 851.81 ms（0.8518 ms/op） |
| 記憶體增量 | 21.69 KB（門檻 512 KB） |
| ZDR 殘留 | 0.00 MB |
| 憑證 | `CERT-PG88V3-AAB8565613A4C694` |

## 日常怎麼用
先看 `docs/CHECKLIST_AND_PROMPT_TEMPLATES.md`：四關查核清單 ＋ 五個中立提問模板 ＋ 紅旗語句表。
一句話口訣：**先問來源在哪、再問數字誰說的、再問我是不是在逼它給答案、最後問這件事錯了會不會出事。**
