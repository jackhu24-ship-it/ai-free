# Git 超大物件清單（Oversized Object Inventory）

> 量測時間：2026-12-06 08:56 CST（重開機後、DriveFS 重啟後）
> 量測方式：直接列舉 `.git/objects` 檔案大小（免 `git rev-list`，避免 DriveFS `TOO_MANY_OPEN_FILES` 復發）＋ `git cat-file -s` 驗證目標物件。
> 用途：GitHub 單檔 100 MB 硬牆之推送前掃描基準（PITFALL-159 / PITFALL-160）。

## 一、物件庫總量（`git count-objects -vH`）

| 指標 | 數值 |
| :--- | ---: |
| loose objects | 23,073 |
| loose size | 3.68 GiB |
| packs | 5（16.10 MiB） |
| garbage | 4（1.71 GiB，皆為 `43/tmp_obj_*`） |
| prune-packable | 627 |

## 二、≥ 20 MB 物件清單（實測）

| # | SHA / 檔名 | 大小 | 類型 | 處置 |
| :-: | :--- | ---: | :--- | :--- |
| 1 | `43476e02390006d85634b5baaa3ca0fc7aebc707` | **3,569,712,755 B（3.57 GB / 3.32 GiB）** | 真實 blob | **唯一超過 GitHub 100 MB 上限者**；歷史路徑 `00_👑_霸丸總指揮官專用特區/PHANTOM_GRID_ARIA_TITAN_RELEASE_20261011_213126.zip`（工作區已無此檔，僅存在歷史）；不在任何遠端 ref。 |
| 2 | `43/tmp_obj_KKTXju` | 688.1 MB | 垃圾暫存（非合法物件） | 2026-10-13 中斷寫入殘留；`git prune` 可清。 |
| 3 | `43/tmp_obj_t4BtPS` | 432.3 MB | 垃圾暫存 | 同上。 |
| 4 | `43/tmp_obj_dwUlPe` | 319.3 MB | 垃圾暫存 | 同上。 |
| 5 | `43/tmp_obj_V7Jq4E` | 315.1 MB | 垃圾暫存 | 同上。 |
| 6 | `03c6c4d89d24f896bc8bc2d62a99b3dc77542923` | 27.2 MB | 真實 blob | 見於 `bc6cf4d`、`5f04111`（2026-11-26 arsenal 合流）。 |
| 7 | `6bb5e62cf28f52397be9904e164d93e339573bc5` | 20.7 MB | 真實 blob | 路徑查詢因 DriveFS 讀取失敗未完成（非超標，不影響推送）。 |

## 三、結論

1. **真正阻擋 GitHub 的只有 1 顆**：`43476e02…`（3.57 GB）。其餘真實 blob 皆 < 100 MB。
2. **4 顆 `tmp_obj_*` 合計 1.71 GiB 不是物件**，只是中斷寫入的垃圾；清了可讓 `.git` 從 3.68 GiB 降到約 1.9 GiB（不含 pack）。
3. 既有「加法分支」封箱（`seal-cad-analog-remotion-2026-12-06` @ `967861d7…`）不含此 blob，已安全上 GitHub；完整 117 commit 歷史若仍要上雲，唯一合法途徑是改寫歷史移除該 blob（須統帥明令特許）。
4. **安全清理指令（待統帥放行後執行）**：`git prune --expire=now`（僅移除不可達／tmp 垃圾，不動任何 ref 與 commit）。執行前須確認無 `git` 孤兒行程、DriveFS `TOO_MANY_OPEN_FILES = 0`。

## 四、量測備註（PITFALL-160 現場）

- 本輪以 `git rev-list --objects --all` 嘗試補路徑時，DriveFS 主行程 Handle 衝到 **11,102**、日誌 1,500 行內出現 **255 次** `TOO_MANY_OPEN_FILES`，`git` 立即回 `fatal: not a git repository`（假死）。
- 已停止列舉、重啟 `GoogleDriveFS.exe`（Handle 降至 199 / 2,552），G 槽讀取恢復。
- 故本清單改用「直接讀 `.git/objects` 檔名與大小」完成，全程不觸發大量物件開啟。
