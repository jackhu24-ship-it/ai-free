# 裝備四子 SPEC：Room 1~5 自學模組自測

> 既有實作位於 `03_研發專區/PHANTOM_GRID_Cognitive_Evolution`，本子 SPEC 不重造，只加整合門禁。圖見 `mmd/`。

## 表一 規則
| 項目 | 規則 |
| :--- | :--- |
| 被測對象 | Cognitive_Evolution/07_混沌門禁驗收_Level5_Tests（實測 33 項） |
| 執行方式 | 子行程 pytest，逾時 300s |
| 重試 | 最多 1 次，只為吸收 Z3 冷啟動等計時抖動 |
| 已知抖動 | test_blackbox_1_z3_adversarial_geometry：首次 91ms > 50ms 門檻，後續 3 次全過 |
| 範圍限制 | 驗證既有模組可運行；不代表 Voyager 技能自生已產出技能 |
