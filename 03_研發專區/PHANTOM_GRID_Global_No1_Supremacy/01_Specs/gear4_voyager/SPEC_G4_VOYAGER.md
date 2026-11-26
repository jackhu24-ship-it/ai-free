# 裝備四子 SPEC：Voyager 技能庫（驗證入庫）

> 圖見 `mmd/`。既有 `skill_library_manager.py`（Cognitive_Evolution）以 exec 在行程內直接執行且無驗證，本模組補上驗證層。

## 表一 規則與邊界
| 項目 | 規則 |
| :--- | :--- |
| 入庫條件 | AST 靜態檢查通過 + 至少 1 個測試案例 + 沙盒子行程內全部通過 |
| import 白名單 | re, json, math, datetime |
| 禁用 | exec, eval, open, compile, __import__, input, dunder 屬性 |
| 沙盒 | 子行程、無 shell、逾時 5 秒、環境清洗 |
| 種子技能 | 5 個，來自 10/20–10/21 真實踩坑（no-reply、deadline、GitLab Rule 62、.mmd Rule 58、CP950 Rule 61） |
| 重驗 | revalidate_all 重跑每個技能，竄改或失效會被標出 |
| **誠實界線** | 種子技能為人工整理，**不是 LLM 自動發現**；本模組做驗證與入庫，不做自動提煉 |
| 防護限度 | AST 黑名單 + 子行程不等於真正隔離；不應用於執行不受信任的任意程式 |
