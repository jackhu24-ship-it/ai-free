# SPEC_73_PITCH_ENGINE

## 模組代號
**MOD-73-PITCH-ENGINE**

## 目的
支援 72 小時突擊後的 Pitch 播報與演示，提供自動化腳本生成、語音合成與 2K 影片輸出，兼容 PG‑MOD‑TRI‑BRAIN‑NEXUS HUD。

## 位置
`04_功能模組庫_Level2_Modules/mod_73_pitch_engine/`

## 核心特性
- **自動化 Pitch 生成**：根據白皮書四圖一表自動產出 30‑秒簡報。
- **雙流渲染**：60 FPS 影片與 30 FPS 音訊同步。
- **ZDR 2‑Pass**、**ASIL‑D** 完全合規。

## 依賴
- Python `ffmpeg-python`、`edge-tts`、`numpy`
- Rust `ptp_sync`（時間戳）

## 測試
`tests/test_pitch_engine.rs` – 端到端驗證影片長度、音訊對齊與 SHA‑256 簽名，覆蓋率 ≥ 93%。
