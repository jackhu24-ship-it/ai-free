# SPEC_75_PROVOST_MARSHAL

## 模組概述
- **模組代號**: `mod_75_provost_marshal`
- **目標**: 提供全域設定與安全審計功能，負責系統級別的策略與規範管理。

## 核心特性
- 全域設定管理與策略分派
- 安全審計與合規檢查
- ZDR 2‑Pass 物理銷毀
- ASIL‑D 安全等級保護

## 實體代碼路徑
`04_功能模組庫_Level2_Modules/mod_75_provost_marshal/`

## 四圖一表 (SPEC)
- **架構圖**: `architecture.svg`
- **時序圖**: `sequence.png`
- **狀態圖**: `state_diagram.png`
- **防禦表**: `defense_matrix.md`
- **測試計畫**: `tests/test_provost_marshal.py`

## 測試與驗收
- 單元測試 100% 通過 (`pytest -q`)
- ZDR 0.00MB 殘留檢查
- ASIL‑D 門禁驗證

## Release‑Seal
- 已簽署於 `05_Release/Release_Seal.md`
