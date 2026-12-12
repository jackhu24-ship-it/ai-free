# PHANTOM_QUEUE.md — 即時審核與落地清單（DOJO 2.0）

> 本清單是落地執行的輸入。回流記錄正本在 `CLAUDE.md` §6（RB 編號逐筆登錄）；本表是落地佇列，雙平台依 `[x]` 且未「已落地」之列執行搬移。

```mermaid
flowchart TD
    A[Maker 產出模組草稿] --> B[壓縮為 zip 回流 不用解壓直接審核]
    B --> C[CLAUDE.md 回流記錄 RB-###<br/>狀態：已回流待驗]
    C --> D{統帥圖形介面驗收<br/>看壓縮包清單+測試證據}
    D -->|退回| A
    D -->|通過勾 x| E[狀態：已驗收待落地交辦]
    E --> F{雙平台開工對帳<br/>Antigravity / OpenCode}
    F --> G[sync_phantom_land.py --dry-run 預覽]
    G --> H[正式落地 SHA-256 複驗]
    H --> I[已落地 + 時間戳記<br/>CLAUDE.md 與本表同步更新]
```

權限邊界：Maker（Claude Code／fcc）只產出與回流登錄；統帥驗收放行；Antigravity／OpenCode 唯一正式落地與清 `.bak` 執行者（VS Code 終端機內正式落地需設定 `PHANTOM_ALLOW_VSCODE_LAND=1`）。

## 落地佇列

| RB編號 | 標題 | 回流zip路徑 | 正式落地目標路徑 | SHA-256 | 狀態 | 時間 |
|---|---|---|---|---|---|---|

## 登記與執行規則

- 新模組一律壓縮回流：`_phantom_review/_external/<模組名>.zip`（待入外部模組庫）或 `_phantom_review/_internal/<模組名>.zip`（待入 DOJO 內部）；壓縮包內含同名模組資料夾。
- 登記時同步在 `CLAUDE.md` §6 新增 RB 記錄列（狀態：已回流待驗）。
- 模組名須符合 `^[a-z][a-z0-9]*(?:[_-][a-z0-9]+)*$`，且不得與模組庫既有資料夾或佇列其他列撞名。
- 審核看壓縮包清單即可，不必解壓；正式落地前先跑 `--dry-run`。
- 落地成功後腳本自動複驗 SHA、回寫本表與 CLAUDE.md 記錄為「已落地」並移除暫存來源 zip；失敗保留來源且不標記已落地。
- `.bak` 備份檔僅於確認新版正常後清理（`--clean-bak`）。
