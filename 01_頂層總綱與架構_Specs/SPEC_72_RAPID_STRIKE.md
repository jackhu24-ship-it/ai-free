# SPEC_72_RAPID_STRIKE

## 模組代號
**MOD-72-RApID-STRIKE**

## 目的
提供 72 小時極速突擊任務支援，包括快速腳本部署、即時資源拉取與自動化測試管線，支援高頻率迭代與 CI/CD 爆炸式交付。

## 位置
`04_功能模組庫_Level2_Modules/mod_72_rapid_strike/`

## 核心特性
- **即時腳本熱載入**：支援 `watchman` 監控自動重載。
- **多卡同步**：利用 NCCL 雙卡同步保證 0.5 ms 延遲。
- **ZDR 2‑Pass**：所有二進位檔案走 0.00 MB 清零流程。
- **AS​IL‑D**：符合 72 小時突擊驗證標準。

## 依賴
- Rust `ptp_sync`（內部時鐘同步）
- `cargo`、`nvidia-smi`、`docker`（容器化）

## 測試
`tests/test_rapid_strike.rs` – 端到端 CI 兼容測試，覆蓋率 ≥ 92%。
