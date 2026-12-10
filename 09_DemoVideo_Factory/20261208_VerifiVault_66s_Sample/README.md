# VerifiVault WASM · 66 秒技術 Demo 影片（樣片）

> 交付日：2026-12-08 CST ｜ 素材來源：`01_賽事專區/202612_DoraHacks_Terminal3_Agent_Micro_Grant`
> 製作：PHANToM GRID · 純代碼渲染（PIL 逐格 + ffmpeg + edge-tts），無外部素材、無版權風險

## 一、影片規格

| 項目 | 實測值 |
| :--- | :--- |
| 檔案 | `01_Video/VerifiVault_Demo_66s_1080p.mp4` |
| 解析度 / 幀率 | `1920x1080` · `30 fps` · `1,993` 幀 |
| 長度 | `66.43 s` |
| 大小 / 位元率 | `5,704,740 B` (5.44 MB) · `685 kbps` |
| 影像 | H.264 High@4.1 · CRF 18 · yuv420p · GOP 60 · `+faststart` |
| 音訊 | AAC 192k / 48 kHz 立體聲 · Peak `-1.49 dB` · RMS `-19.0 dB`（無削波） |
| 旁白 | edge-tts `en-US-AndrewNeural`（詞級時間碼驅動字幕） |
| 語言 | 全英文，CJK 洩漏 `0%` |

## 二、七段分鏡（時間軸）

| 段落 | 起始 | 長度 | 內容 |
| :--- | :---: | :---: | :--- |
| 1 Hook | `0.00` | `6.54 s` | "EVERY AI AGENT SAYS IT IS PRIVATE." → "PROVE IT." |
| 2 Title | `6.54` | `8.42 s` | VerifiVault WASM + `26,228 B` / `0` 依賴 / Rust 編譯 |
| 3 Problem | `14.96` | `11.94 s` | 裝置 → 雲端日誌，RAW PII 外流示意 |
| 4 Allow | `26.90` | `10.22 s` | **真實瀏覽器截圖**：ALLOW + receipt `0x6539ed2c719ef646` |
| 5 Deny | `37.12` | `9.00 s` | **真實截圖**：`DENY_PII_EXFIL` / `DENY_LOOP_LIMIT` |
| 6 Proof | `46.12` | `11.40 s` | **真實終端跑分**：1,000 次 · 4.6 ms · 0.00 MB |
| 7 Close | `57.52` | `7.72 s` | 架構流 + 交付指標 + Repo |

## 三、真實性聲明（每個數字都可回查）

| 畫面數字 | 來源 | 檔案 |
| :--- | :--- | :--- |
| `26,228 B` | 實際 wasm 檔大小 | `03_Evidence/` + `dist/verifivault_wasm.wasm` |
| `1,000` calls / `4.6 ms` | **本機實跑** `node tests/verify_wasm.mjs` | `03_Evidence/REAL_node_test_output.txt` |
| `0.00 MB` 殘留 | 該次實跑輸出 `zdr_residual_mb: 0` | 同上 |
| `ALLOW / -1 / -3` 判定 | 真實 WASM 於 Chrome 瀏覽器執行後截圖 | `03_Evidence/shot_*.png` |
| receipt `0x6539ed2c719ef646` | 實跑 digest | 同上 |
| `6/6 gate audit` / `4/4 tests` | `08_AuditReceipts/WORM_GATE_AUDIT_RECEIPT.json` | 賽事資料夾 |

> ⚠️ 誠實備註：文件上記錄的壓力測試為 `3.30 ms`，本機本次實測為 **`4.6 ms`**。
> 影片一律採用**本次實測值**，未沿用文件舊值，避免誇大。

## 四、品管紀錄

- 逐幀序列渲染 → ffmpeg 單趟編碼，`nb_frames=1993` 與時間軸 `66.43 s × 30 fps` 完全一致。
- 8 點抽幀聯絡簿：`04_QA/contact_sheet_8frames.png`（涵蓋全部 7 段）。
- 字幕由 TTS 詞邊界驅動（非人工估算），誤差 < 1 幀。
- 音訊 `astats` 檢測：峰值 `-1.49 dB`（未觸及 0 dBFS）、無 flat factor（無爆音）。
- 全片無中文字元（符合賽事 0% CJK 規定）。

## 五、可重製方式

```bash
cd 00_Pipeline
python capture.py     # 1. 實跑 node 測試 + 瀏覽器真截圖  -> sbx/
python build.py       # 2. TTS + 時間軸 + 音床 + 逐幀渲染    -> out/*.mp4
```

參數集中在 `00_Pipeline/build.py` 頂部（`VOICE` / `RATE` / `W, H, FPS` / `SCENES`），
改文案或改賽事只要換 `SCENES` 的 `vo` 與畫面函式即可，無需重寫管線。
