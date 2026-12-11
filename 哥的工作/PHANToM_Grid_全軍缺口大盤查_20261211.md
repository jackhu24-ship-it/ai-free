# PHANToM Grid 全軍缺口大盤查報告 — 2026-12-11

> 執行：小米（OpenCode）｜性質：唯讀盤查＋本報告落盤（未刪、未改、未修任何模組）
> 方法：腳本實掃母艦檔案系統與四總帳（存在性／命名對齊／測試檔存在性／封印比對），數字皆為實跑輸出，非抽樣推論。

## 一、總覽數字（修正版，含方法註記）

| 指標 | 數字 |
| :--- | ---: |
| 完成共接七大抽屜模組目錄 | 218（01:55、02:30、03:51、04:23、05:18、06:40、07:1） |
| matrix 登記 ID（各命名體系合計） | 216 |
| global activation 登記 ID | 211 |
| intent router auto_dispatch 目標（不重複） | 61 |
| GLOBAL_ELEMENTS_REGISTRY 首欄列 | 165 |
| 全域技能目錄 `.agents/skills` | 278（缺 SKILL.md 者 0；DOJO 未精選 51） |
| 空目錄 | 0 |
| Git（master, HEAD 2b4b8f2）未提交項 | 71（修改 15、未追蹤 56） |

## 二、缺口清單（依嚴重度）

### P0 — 地基與跨平台互通
1. **三端 Symlink 失效＋雙端憲法內容分歧**：G 槽 `AGENTS.md`（59 行）與 C 槽同名檔（46 行）皆為一般檔案、`is_symlink=False`、SHA-256 前綴分別 `78798508…`／`6d9b6186…`。handoff 封箱紀錄為「3/3 Symlink OK」，現況與紀錄不符；靠 seal.json（5/5 檔比對一致）撐住一致性。
2. **Antigravity worktree 落後母艦**：官方 verify 判定 `seal=OK, drift=[]`，但檔案層計數為母艦 7,222 檔 vs worktree 7,131 檔、`differ=4`（matrix、global activation、intent router、constitution_guard 四配置）、`only_mother=91`。對端回執狀態仍為 NONE。

### P1 — 治理與追溯
3. **模組命名未對齊 124/218 目錄**：目錄名在 matrix／global 的 canonical 名稱集合中找不到對應；其中 77 個具備 `test_closure.py`，顯示多為實體模組而非空殼，屬「命名／追溯失聯」型缺口（盤點方法以名稱對齊計數，改名史使本數偏高，但失聯本身即治理缺口）。
4. **registry 未登錄 51 項**：matrix ID 不在 GLOBAL_ELEMENTS_REGISTRY 首欄者 51（反向缺口 0：註冊表列全數在 matrix 中）。
5. **matrix↔global 差異**：matrix 有、global 無 6 項（M112_BILATERAL_FORCE_SAFETY_FUSE_V2_SS、MOD_SOVEREIGN_FABRICATOR、PG-MOD-00-V2-OMEGA-BOOTLOADER、PG-MOD-88、PG-MOD-97、PG-MOD-98）；global 有、matrix 無 1 項（`mod_ai_hallucination_guard_v3_ss`，疑似與 PG-MOD-88 同系命名未對齊，待核）。
6. **壞路徑 2 條**：PG-MOD-97／98 的 matrix 路徑指向舊式平面路徑，全母艦抽屜搜尋無此目錄（98 另有 intent 註記 `archived_not_implemented`，但 matrix 仍指不存在路徑）。
7. **疑似雙胞胎 4 組**（PITFALL-117 對象，`mod_` 前綴有無互見，內容差異本輪未比對）：
   `neural_gravity_manifold`、`operation_sovereign_dominion`、`synapse_quantum_entanglement`（皆 01 抽屜）、`chrono_predictive_shield`（02 抽屜）。完全同名重複為 0。
8. **標準測試檔缺失**：無 `tests/` 目錄 31 個、無 `test_closure.py` 87 個（40%）、無 `src/` 27 個、無 README 僅 1 個。測試檔「有無」≠「通過」；本輪除 PG-MOD-107 外未重跑各模組測試。

### P2 — 資訊與覆蓋邊緣
9. **DOJO 未精選技能 51**：`.agents/skills` 278 目錄全數具 SKILL.md，但 builder CURATED 227，未入選者多為舊名／別名技能（builder 本身有 WARN 清單）。
10. **盤點檔過期**：`MODULE_INVENTORY_SIX_DOMAINS.md/.csv` 皆不含 PG-MOD-106 與 PG-MOD-107（四總帳為新），誤用風險存在。
11. **模組內 SKILL.md 覆蓋 69/218**：多數模組靠 `.agents` 全域技能掛載，模組本體不自帶技能檔，與第 3 項命名失聯疊加追溯難度。

### 營運面遺留（先前工序實證）
12. 球球每日巡檢基準未建（12/12 07:00 首跑待驗）；Gmail/日曆未串接、Spaces 未實戰（PG-MOD-107 能力半套待驗）。
13. 座艙模型 Muse Ember 1.1 免費期至 2026-12-15，12/16 起計價，待統帥定去向。
14. Rust 預設 toolchain（GNU/MSVC）連結器缺件；PG-MOD-107 以 gnullvm toolchain 繞行驗證通過，其他模組用預設 `cargo` 仍可能撞牆。

## 三、建議處置序（本輪皆未執行，待統帥裁示）
1. Symlink 修復方案（屬核心檔，須統帥授權後動工）。
2. Antigravity worktree 同步＋補回執（91 檔落差來源盤點）。
3. PG-97/98 matrix 路徑更正或正式退役標記；51 項 registry 補登；6+1 項 matrix↔global 差異對齊。
4. 124 命名失聯分批對齊（優先 77 個有測試之實體模組）；4 組雙胞胎逐組內容比對後裁決合併／退役。
5. 87 缺 closure 模組補標準測試或標 legacy 豁免；inventory 再生或退役。
6. Git 71 項未提交分批收容（需統帥令）。

## 四、盤查限制聲明
- 本輪為靜態盤查（存在性與命名對齊），未重跑 218 模組測試；「缺 test_closure.py」可能含替代命名之測試。
- 命名對齊以名稱集合比對計數，改名／別名史可能高估失聯數，但失聯事實本身成立。
- PG-MOD-107 於本會話已實跑：Python Gate 1/2＋球球入隊測試 PASS、Rust 沙盒 cargo test 5/5 PASS、YAML／DOJO／封印複驗 PASS。
