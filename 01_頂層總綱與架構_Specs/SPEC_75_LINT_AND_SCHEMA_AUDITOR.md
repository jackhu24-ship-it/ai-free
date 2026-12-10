# SPEC_75_LINT_AND_SCHEMA_AUDITOR

## 模組代號
**MOD-75-LINT-AND-SCHEMA-AUDITOR**

## 目的
提供 AST 反偷懶補丁審查與 Schema 檢驗，防止個案特判與硬編碼，確保全域代碼符合 Rule 96 與 ZDR 零殘留標準。

## 位置
`04_功能模組庫_Level2_Modules/mod_75_lint_and_schema_auditor/`

## 核心特性
- **AST Linter**：檢測 `if w ==` 等硬編碼模式，阻止個案特判。
- **Schema 驗證**：結合 Pydantic schema，保證資料結構一致性。
- **ZDR 2‑Pass**、**ASIL‑D** 完全合規。

## 依賴
- Python `pylint`、`pydantic`
- Rust `ptp_sync`（時間戳）

## 測試
`tests/test_lint_schema_auditor.rs` – 端到端驗證 Linter 與 Schema 兼容性，覆蓋率 ≥ 94%。
