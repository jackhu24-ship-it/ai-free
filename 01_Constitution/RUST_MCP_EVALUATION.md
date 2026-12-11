# phantom-rust-mcp 整合碼靜態評估（天文台資料，2026-12-11）

- 狀態：僅靜態審查。未編譯、未執行、未入庫；本檔存於沙盒，非 SSOT。
- 審查範圍：使用者貼上的整合版 `src/main.rs`（scan_dependencies、run_stress_test、cleanup_temp_dir、JSON-RPC 路由與主迴圈）與其 CLAUDE.md／settings.json 配套說明。

## 工具分工裁決（依 Maker-Checker 邊界）

| 工具 | 性質 | 裁決 |
| :--- | :--- | :--- |
| scan_dependencies | 唯讀掃描、輸出統計 | 可採為裁決方助手；maker 僅可在沙盒副本使用唯讀掃描 |
| run_stress_test | 執行任意外部腳本（.py/.ps1/.sh/.exe） | 正式測試執行器歸裁決方；禁止 maker 自動放行呼叫 |
| cleanup_temp_dir | 刪除目錄（可選零值覆寫） | 禁止 maker 自動呼叫；僅裁決方在 dry_run 預覽後執行，範圍限 C 槽沙盒暫存根 |

## 阻擋項（採用前必須修正）

1. 建置路徑：天文台範例在 G 槽 `target\release` 編譯，違反 Rule 257。必須改在 C 槽 NVMe 沙盒建置，產物再依白名單流程入庫。
2. 專案根目錄 `CLAUDE.md`：禁止另立根目錄規範檔與 `AGENTS.md` 雙頭管理造成漂移。Maker 試驗只能用沙盒內生成的唯讀指令快照。
3. `permissions.allow` 自動放行：天文台範例自動放行壓測與清理工具，與邊界律衝突。自動放行最多只可給唯讀 scan；執行與刪除類工具每次由裁決方派發。
4. 遠端觸發（Telegram/Discord）：外部訊息直接驅動本機執行任意任務，超出工具平台邊界，本階段不啟用。

## 程式碼靜態缺點（按嚴重度）

### 高
- `run_stress_test` 對 `script_path` 無白名單：任何可執行路徑皆可跑，製造方可借此繞過檢查腳本自選尺。採納時必須改為裁決方凍結的腳本清單。
- `run_stress_test` 用 `cmd.output()` 全量緩衝後才截斷：腳本狂印輸出時記憶體先爆，`clip_output` 保不住。需改串流截斷。
- `cleanup_temp_dir` 後備驗證（allowed_root 不存在時）只看資料夾名含 `test` 等字：`latest` 也含 `test` 會計入可刪；且後備分支回傳未 canonicalize 的路徑，符號連結逃逸防護不一致。
- ZDR 覆寫錯誤被吞掉（`let _ =`）：覆寫失敗時報告仍宣稱已零值覆寫，屬過度宣稱，須回報實際失敗檔數。

### 中
- 解析錯誤回應的 `id` 為 `None`，且序列化設定會略過欄位；JSON-RPC 規範要求 parse error 回 `id: null`，現寫法缺欄位。
- Rust 依賴擷取在 `/* ... */` 結束後丟棄同行後段程式碼，可能漏採同行後面的 `use`；`//` 字串內截斷亦為啟發式誤差。
- Python 依賴擷取為逐行啟發式：跨行 import、字串內 `#`、動態 import 都會誤判。它是「快速近似掃描」，不得宣稱為精確 AST 依賴圖。
- 掃描目標為單一檔案時，`strip_prefix` 結果為空字串，報告中的相對路徑欄位變空。

### 低
- 協定版本硬編碼 `2024-11-05`，與較新 MCP 客戶端協商時可能需調整。
- `initialize` 未讀取客戶端參數；未知通知靠「無 id 不回應」處理，行為可接受但建議顯式忽略已知通知方法。

## 採用路徑（若監工日後核准）

1. 先盤點既有 PHANToM Rust／MCP 資產，確認不重複造輪（PITFALL-117）；沿用既有者優先擴充，不另立雙胞胎。
2. 在藍圖上增補工具層節點（四圖 v2），凍結後才於 C 槽沙盒建置與煙霧測試（initialize、tools/list、scan 假目錄）。
3. scan 工具先行驗收；stress 與 cleanup 僅裁決方持有，正式入庫前完成 Rule 285 抽屜歸屬與四總帳接線（Rule 177）並實跑閉環。

## 與無訂閱路線的關係

Claude Code 介面本身不需 Anthropic 訂閱即可被使用，前提是透過 FCC 本地代理把後端換成本機 Ollama 或免費雲端層；介面與工作流來自 Claude Code CLI，智力上限來自被路由的模型。PHANToM 現行 OpenCode 路線已在無 Claude 訂閱下完成藍圖與實測，FCC 路線定位為第三製造面而非地基。
