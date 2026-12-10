# 考題 → 風格 自動路由報告

> 產生時間：2026-12-09 08:41　｜基因庫 `style_genome.yaml` v1.1.0　｜共 6 題

評分＝契合×0.40 ＋ 評審×0.25 ＋ 氣質×0.15 ＋ 正式度×0.10 ＋ 可讀×0.10（權重隨平台調整）

### QNX Global Hackathon

- 平台：`devpost`（Devpost（企業獎金賽））｜片長 60.0s｜考題 408 字
- 偵測領域：`hardware`

| # | 風格 | 總分 | 契合 | 評審 | 氣質 | 可讀 | 判定 |
| :--: | :-- | --: | --: | --: | --: | --: | :-- |
| 1 | `isometric_2p5d` 等角 2.5D 架構 | 0.878 | 1.00 | 0.85 | 0.75 | 0.85 | ✅ 選定 |
| 2 | `keynote_minimal` Keynote 極簡 | 0.663 | 0.00 | 1.00 | 0.81 | 0.98 |  |
| 3 | `dark_hud` Dark HUD 科技感 | 0.587 | 0.20 | 0.70 | 0.72 | 0.93 |  |

> 判定證據：`architecture`、`system`、`hardware`、`integration`、`rtos`、`embedded`、`firmware`、`asil`

**編排（technical）**：intro `isometric_2p5d` 9.0s → body `isometric_2p5d` 39.0s → outro `keynote_minimal` 12.0s

**旁白契約**：`en-US-AndrewNeural`　總工程師、先講系統再講零件、帶方向詞


---

### AGENT STACK 48

- 平台：`lablab`（lablab.build / Starfield（Maker 週末賽））｜片長 60.0s｜考題 301 字

| # | 風格 | 總分 | 契合 | 評審 | 氣質 | 可讀 | 判定 |
| :--: | :-- | --: | --: | --: | --: | --: | :-- |
| 1 | `terminal_native` 終端機原生 | 0.942 | 1.00 | 0.85 | 0.90 | 0.98 | ✅ 選定 |
| 2 | `dark_hud` Dark HUD 科技感 | 0.933 | 0.90 | 1.00 | 0.92 | 0.96 |  |
| 3 | `isometric_2p5d` 等角 2.5D 架構 | 0.692 | 0.42 | 0.70 | 0.93 | 0.96 |  |

> 判定證據：`toolchain`、`install`、`build`、`reproducible`、`cli`

**編排（technical）**：intro `terminal_native` 9.0s → body `terminal_native` 39.0s → outro `dark_hud` 12.0s

**旁白契約**：`en-US-BrianNeural`　旁觀式、只念指令與結果、零形容詞

> ⚠️ renderer 's_terminal' 尚未實作；視覺契約仍完整產出，可先用 s1_hud/s2_keynote 近似，或依 spec 補實作（新增 pack 不必改路由）

---

### Physical Engineering's Last Exam

- 平台：`kaggle`（Kaggle（數據科學競賽））｜片長 75.0s｜考題 323 字

| # | 風格 | 總分 | 契合 | 評審 | 氣質 | 可讀 | 判定 |
| :--: | :-- | --: | --: | --: | --: | --: | :-- |
| 1 | `dashboard_live` 即時儀表板 | 0.993 | 1.00 | 1.00 | 0.98 | 0.98 | ✅ 選定 |
| 2 | `terminal_native` 終端機原生 | 0.662 | 0.45 | 0.70 | 0.88 | 0.96 |  |
| 3 | `dark_hud` Dark HUD 科技感 | 0.648 | 0.25 | 0.85 | 0.97 | 0.98 |  |

> 判定證據：`leaderboard`、`accuracy`、`rmse`、`validation`

**編排（technical）**：intro `dashboard_live` 11.25s → body `dashboard_live` 48.75s → outro `terminal_native` 15.0s

**旁白契約**：`en-US-AndrewNeural`　數據播報、每個形容詞都要有數字撐腰

> ⚠️ renderer 's_dashboard' 尚未實作；視覺契約仍完整產出，可先用 s1_hud/s2_keynote 近似，或依 spec 補實作（新增 pack 不必改路由）

---

### Name That LLM Fingerprinting

- 平台：`kaggle`（Kaggle（數據科學競賽））｜片長 60.0s｜考題 288 字

| # | 風格 | 總分 | 契合 | 評審 | 氣質 | 可讀 | 判定 |
| :--: | :-- | --: | --: | --: | --: | --: | :-- |
| 1 | `dashboard_live` 即時儀表板 | 0.993 | 1.00 | 1.00 | 0.98 | 0.98 | ✅ 選定 |
| 2 | `dark_hud` Dark HUD 科技感 | 0.548 | 0.00 | 0.85 | 0.97 | 0.98 |  |
| 3 | `editorial_news` 新聞紀錄片 | 0.502 | 0.33 | 0.35 | 0.71 | 0.91 |  |

> 判定證據：`metrics`、`leaderboard`、`accuracy`

**編排（technical）**：intro `dashboard_live` 9.0s → body `dashboard_live` 39.0s → outro `dark_hud` 12.0s

**旁白契約**：`en-US-AndrewNeural`　數據播報、每個形容詞都要有數字撐腰

> ⚠️ renderer 's_dashboard' 尚未實作；視覺契約仍完整產出，可先用 s1_hud/s2_keynote 近似，或依 spec 補實作（新增 pack 不必改路由）

---

### Ultimate AI Game Hackathon

- 平台：`lablab`（lablab.build / Starfield（Maker 週末賽））｜片長 45.0s｜考題 217 字
- 偵測領域：`gaming`

| # | 風格 | 總分 | 契合 | 評審 | 氣質 | 可讀 | 判定 |
| :--: | :-- | --: | --: | --: | --: | --: | :-- |
| 1 | `vhs_retro` 復古 VHS / 80s | 0.774 | 1.00 | 0.35 | 0.83 | 0.80 | ✅ 選定 |
| 2 | `terminal_native` 終端機原生 | 0.637 | 0.15 | 0.85 | 0.90 | 0.98 |  |
| 3 | `dark_hud` Dark HUD 科技感 | 0.611 | 0.00 | 1.00 | 0.92 | 0.96 |  |

> 判定證據：`game`、`retro`、`arcade`、`fun`、`playful`、`player`

**編排（default）**：intro `keynote_minimal` 8.1s → body `vhs_retro` 27.9s → outro `terminal_native` 9.0s

**旁白契約**：`en-US-EmmaNeural`　亢奮、短句、允許幽默但不失焦

> ⚠️ renderer 's_vhs' 尚未實作；視覺契約仍完整產出，可先用 s1_hud/s2_keynote 近似，或依 spec 補實作（新增 pack 不必改路由）

---

### Abu Dhabi Health AI Challenge (護欄測試)

- 平台：`devpost`（Devpost（企業獎金賽））｜片長 60.0s｜考題 295 字
- 偵測領域：`health`、`vulnerable`

| # | 風格 | 總分 | 契合 | 評審 | 氣質 | 可讀 | 判定 |
| :--: | :-- | --: | --: | --: | --: | --: | :-- |
| 1 | `editorial_news` 新聞紀錄片 | 0.793 | 1.00 | 0.35 | 0.92 | 1.00 | ✅ 選定 |
| 2 | `keynote_minimal` Keynote 極簡 | 0.663 | 0.00 | 1.00 | 0.81 | 0.98 |  |
| 3 | `isometric_2p5d` 等角 2.5D 架構 | 0.578 | 0.00 | 0.85 | 0.75 | 0.85 |  |

> 判定證據：`health`、`patient`、`accessibility`、`elderly`、`care`、`hospital`、`clinical`、`triage`

**編排（narrative）**：intro `editorial_news` 13.2s → body `editorial_news` 33.6s → outro `keynote_minimal` 13.2s

**旁白契約**：`en-US-AriaNeural`　報導體、先講人再講技術、語速放慢 10%

> ⚠️ renderer 's_editorial' 尚未實作；視覺契約仍完整產出，可先用 s1_hud/s2_keynote 近似，或依 spec 補實作（新增 pack 不必改路由）

---
