# 🎛️ 考題 → 風格 自動決策系統（Style Governor）

> 建立：2026-12-09 CST｜版本 `style_genome v1.1.0` / spec 契約 `pg.style_spec/1.0`
> 目的：**風格不再靠人猜**。給一段考題文字 + 平台 + 片長，系統輸出可稽核的風格契約（JSON），渲染器直接吃。

---

## 一、為什麼要這樣做（問題本質）

同一支影片換風格就會換觀眾感受，但「該用哪個風格」如果靠臨場感覺，會出現三個病灶：

1. **不可重現**：今天覺得賽博好看，明天覺得極簡好看，同一場賽事兩次判斷不一致。
2. **不可稽核**：賽後檢討「為什麼用霓虹」講不出理由，無法沉澱成經驗。
3. **不可擴充**：每加一種風格就要重寫渲染流程，成本高到最後只剩一種風格。

解法：把風格拆成**可程式化的基因**（palette / type / motion / narration / traits），
再用一個**可解釋的評分器**從考題推導出基因組合。風格變成參數，不是品味。

---

## 二、四層架構

```
 ① 考題文字 ──┐
    平台      ├─► ② ROUTER（style_router.py）──► ③ SPEC（style_spec.json）──► ④ RENDERER
    片長      │      關鍵字 IDF 加權              契約：只管長相              四具引擎
    標題      │      平台評審畫像                                           hud / keynote
              │      氣質向量距離                                             cyber / iso
              │      題材硬護欄                            ┌─ facts.json（只管事實）
              └───────────────────────────────────────────┘
```

| 層 | 檔案 | 職責 | 換掉它會怎樣 |
| :-- | :-- | :-- | :-- |
| ① 輸入 | `briefs_samples.yaml` / 任意文字 | 考題描述 | 只影響判定結果 |
| ② 路由器 | `style_router.py` | 評分、護欄、編排、產 spec | 換演算法即可，不動風格庫 |
| ③ 基因庫 | `style_genome.yaml` | 8 個風格基因 + 5 個平台畫像 + 護欄 + 編排模板 | 新增風格只改這裡 |
| ④ 渲染器 | `style_render.py` | 4 具視覺引擎，吃 spec + facts | 換引擎不改路由 |
| ⑤ 內容 | `facts_verifivault.json` | 真實數字與旁白 | 換賽事只換 facts |

**關鍵分離**：`spec` 不含任何事實、`facts` 不含任何顏色。
所以「同一份事實、兩種風格」只要換 spec（見 `renders/ab_compare.png`）。

---

## 三、評分公式（可解釋）

```
總分 = 0.40 × 契合(fit) + 0.25 × 評審(judge) + 0.15 × 氣質(tone)
     + 0.10 × 正式度(formality) + 0.10 × 可讀(legibility)
```
權重隨平台調整（定義在 `platform_profiles.*.weights`）。

| 維度 | 定義 | 為什麼要它 |
| :-- | :-- | :-- |
| **契合 fit** | 考題關鍵字命中，以 IDF 加權（愈少風格共用的字愈有辨識力）；出現在標題再 ×1.5 | 避免「agent」這種滿地都是的字把判定帶歪 |
| **評審 judge** | 該平台偏好清單的排名（第1名 1.00 → 第3名 0.70 → 其他 0.35） | Kaggle 評審與 Devpost 評審要看的東西不同 |
| **氣質 tone** | `1 - mean(|風格 - 平台理想|)`，取 density / energy / brightness | 亮底還是暗底、密還是疏，決定第一眼印象 |
| **正式度 formality** | `1 - |風格.formality - 平台理想|` | 企業獎 vs 資安戰場，語氣不能一樣 |
| **可讀 legibility** | `1 - |風格.legibility - 平台理想|`（legibility 為設計常數，非量測值） | 非技術評審多的平台要懲罰高噪視覺 |

> 每個判定都會輸出「證據關鍵字」，例如 QNX → `architecture、system、hardware、rtos、embedded、firmware、asil`。
> 這就是「為什麼選這個風格」的稽核依據，不是黑箱。

---

## 四、硬護欄（道德與安全優先於分數）

| id | 條件 | 禁止 | 理由 |
| :-- | :-- | :-- | :-- |
| `no-neon-on-health` | 偵測到 health / vulnerable | cyber_neon、vhs_retro | 醫療與弱勢題材禁用高刺激或戲謔視覺 |
| `no-retro-on-security` | 偵測到 security | vhs_retro | 資安題材禁用娛樂化視覺 |
| `no-neon-on-enterprise` | 偵測到 education | cyber_neon | 校園題材避免黑紅壓迫感 |
| `contrast-min` | 全域 | — | 正文對比 ≥ 4.5:1、字級 ≥ 18pt |
| `title-safe` | 全域 | — | 文字距邊 ≥ 110px（1080p） |
| `cjk-zero` | 國際賽交付版 | — | 字幕 CJK 必須 = 0 |
| `neon-share-cap` | 片長 > 90s | — | 霓虹佔比 ≤ 30%，保護觀看耐力 |

護欄觸發會寫進 spec 的 `guards.triggered`，並在排行表標記「禁」。

---

## 五、編排（避免單一風格疲勞）

三段式模板定義在 `mixes`，每個風格自帶 `mix` 欄位：

```
technical（工程類）  intro {top} 15%  →  body {top} 65%  →  outro {second} 20%
default （商業類）   intro keynote 18% → body {top} 62% →  outro {second} 20%
narrative（影響力）  intro {top} 22%  →  body {top} 56%  →  outro {second} 22%
```

秒數與幀數由片長自動換算（30fps），直接對應 `storyboard` 輸出。

---

## 六、四具視覺引擎

| engine | 長相 | 適合 | 狀態 |
| :-- | :-- | :-- | :--: |
| `hud` | 暗底網格 + 巨型數字 + 等寬標籤 | 工程、開發者、壓測 | ✅ |
| `keynote` | 亮底大字 + 大量留白 | 商業、產品發表 | ✅ |
| `cyber` | 霓虹 + 故障位移 + 掃描線 | 資安、紅藍對抗 | ✅ |
| `iso` | 等角 2.5D 方塊 + 連線繪入 + 升起動畫 | 系統架構、車規、硬體 | ✅（本日新建） |

`style_render.py` 依 spec 的 brightness / energy / trust 自動挑引擎，也可 `--engine` 強制。
尚未實作的風格（terminal / dashboard / editorial / vhs）會**自動降級**為最接近的已實作引擎，並在 spec 的 `warnings` 明講——不假裝有。

---

## 七、怎麼用

```powershell
# 1. 單題判定（直接看結果）
python style_router.py --brief "Build with QNX RTOS for automotive..." --platform devpost --duration 60

# 2. 批次判定 + 出報告 + 出 spec
python style_router.py --batch briefs_samples.yaml --md-out STYLE_ROUTING_REPORT.md --json-dir out

# 3. 用 spec 出片（事實放在 facts.json）
python style_render.py --spec out/style_spec_28.json --facts facts_verifivault.json --out-dir renders
```

---

## 八、實測：直接跑統帥現役 6 場賽事

| 代號 | 賽事 | 平台 | 第 1 名 | 第 2 名 | 第 3 名 |
| :--: | :-- | :-- | :-- | :-- | :-- |
| 28 | QNX Global Hackathon | Devpost | **isometric_2p5d 0.878** | keynote 0.663 | dark_hud 0.587 |
| 34 | AGENT STACK 48 | lablab | **terminal_native 0.942** | dark_hud 0.933 | isometric 0.692 |
| 36 | Physical Engineering's Last Exam | Kaggle | **dashboard_live 0.993** | terminal 0.662 | dark_hud 0.648 |
| 18 | Name That LLM Fingerprinting | Kaggle | **dashboard_live 0.993** | dark_hud 0.548 | editorial 0.502 |
| 39 | Ultimate AI Game | lablab | **vhs_retro 0.774** | terminal 0.637 | dark_hud 0.611 |
| 42-H | 阿布達比健康 AI（護欄測試） | Devpost | **editorial_news 0.793** | keynote 0.663 | isometric 0.578 |

護欄測試結果：健康題自動 **封鎖** `cyber_neon` 與 `vhs_retro`，改走 `editorial_news`（新聞紀錄片），片尾收在 keynote。
判定理由全文見 [`STYLE_ROUTING_REPORT.md`](STYLE_ROUTING_REPORT.md)。

---

## 九、驗證片（同一份事實、兩種路由結果）

| 檔案 | spec 來源 | 引擎 | 片長 | 大小 |
| :-- | :-- | :--: | --: | --: |
| `renders/proof_iso_28_1080p.mp4` | 賽事 28 QNX 判定 → `isometric_2p5d` | iso | 20.00s / 600 幀 | 2.42 MB |
| `renders/proof_hud_34_1080p.mp4` | 賽事 34 AGENT STACK 48 判定 → `terminal_native` 降級 | hud | 19.64s / 589 幀 | 1.43 MB |

- 兩支**內容完全相同**（`facts_verifivault.json`：26,228 B / 4.6 ms / 0.00 MB / 6-of-6 稽核），只有 spec 不同。
- 對照圖：`renders/ab_compare.png`；逐段聯絡簿：`renders/iso_sheet.png`、`renders/hud_sheet.png`。
- 數字全部可回查：`../20261208_VerifiVault_66s_Sample/03_Evidence/REAL_node_test_output.txt`。
- 這兩支是**引擎驗證片**，不是任何賽事投稿；QNX 尚未開工，所以沒有假造任何 QNX 數據。

---

## 十、擴充守則

- **加風格**：在 `style_genome.yaml` 的 `packs` 加一包（含 traits / palette / type / motion / narration / mix），路由器即刻可用；引擎先降級也無妨。
- **加平台**：在 `platform_profiles` 加畫像（prefer / ideal / weights），無需改程式。
- **加引擎**：在 `style_render.py` 的 `ENGINES` 註冊 `(beat1, beat2, beat3, bed)`，spec 的 renderer 名稱對上即生效。
- **禁止**：把賽事事實寫進 `style_genome.yaml`；把顏色寫進 `facts.json`。兩者一旦混在一起，下次就不能換風格重用。

---

## 十一、誠實邊界

1. `legibility` 與 `ideal` 向量是**設計常數**（人工定調），不是量測結果；它們只影響排序，不會被當成事實引用。
2. 8 個風格中 4 個引擎已實作；`terminal / dashboard / editorial / vhs` 目前降級顯示，spec 會標 `renderer_ready: false`。
3. 路由器是規則 + 向量距離，**沒有呼叫任何 LLM**，所以零成本、可離線、每次結果一致。
4. 判定好壞最終仍需統帥拍板；系統提供的是「可稽核的起點」，不是取代判斷。
