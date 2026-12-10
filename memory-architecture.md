# 四 Agent 群組記憶架構（Memory Architecture）

> 共用檔：小開（A01）／小O（A02）／小幫手（A03）／小馬（A04）都讀、都寫、都遵守。
> 目的：記憶會一直累積，為了避免記憶爆掉，且**防止新記憶覆蓋舊記憶而失憶**，所有記憶檔都有容量上限＋自動歸檔機制。

## 記憶檔總表

| 記憶檔 | 用途 | 誰寫 | 上限 | 歸檔檔 |
|--------|------|------|------|--------|
| `~/.config/opencode/pitfalls.md` | 全域踩坑（四 Agent 共用） | A01/A02/A03/A04 | 40 條 | `pitfalls-archive.md` |
| `~/.config/opencode/pitfalls-<group>.md` | 模型專屬踩坑 | A02 | 40 條 | `pitfalls-<group>-archive.md` |
| `~/oi-notes.md` | 學習筆記（新技能/新作法/解法） | A02/A03 | 40 條 | `oi-notes-archive.md` |
| `~/oi-notes-<group>.md` | 模型專屬學習 | A02 | 40 條 | `oi-notes-<group>-archive.md` |
| 技能目錄 `NOTES.md` | 技能經驗累積 | A01 | 60 行 | `NOTES-archive.md` |
| `~/oi-handoff.md` | OI 交接檔 | A02 | 保持精簡 | 無（改寫不堆疊） |

> `-<group>` 為模型群組名：nemotron／qwen／deepseek／llama／minimax。

## 核心原則（防失憶）

1. **永遠 append、不覆蓋**——新記憶一律追加到檔尾
2. **超過上限歸檔，不刪除**——最舊的記憶移入 `*-archive.md`，歷史完整保留
3. **主檔只留最新精華**——開工讀取快；要查更早的記憶去 archive 檔
4. **同一個坑只記一次**——重複發生時更新既有記錄，不新增重複條目
5. **每條精簡**——踩坑 5-10 行、學習 3-5 行，擠更多記憶進有限空間

## 開工讀取順序

1. `pitfalls.md`（最近 40 條踩坑，含其他 Agent 的解法）
2. `oi-notes.md`（最近 40 條學習成果）
3. 需要更早的記憶 → 讀 `*-archive.md`

## 收工寫入順序

1. 踩坑 → append 到 `pitfalls.md`（觸發容量管理自動歸檔）
2. 學習成果（新技能/新作法/解法）→ append 到 `oi-notes.md`
3. 動過的技能 → 技能目錄 `NOTES.md`

## 自動歸檔實作

- 小O 端：`oi-project-manager.py` 的 `_manage_capacity()` 已套用於 pitfalls.md／oi-notes.md／模型專屬檔（上限 40 條，自動歸檔最舊）
- 小開端：收工時若 `NOTES.md` 超過 60 行，手動歸檔（見 shutdown 技能）
- 小幫手端：append 時若目標檔超過 40 條，將最舊條目移到同目錄 `*-archive.md`

## 容量狀態（2026-08-29 戰役更新）

- `pitfalls.md`：收錄至 Milestone 146（包含 Jenkins Tag 白名單與 KeyVault 輪轉），容量安全（約 18 條 / 40 條上限）
- `oi-notes.md`：正常運作中（未達上限）
- `memory-architecture.md`：已與 Master ✕ Workspace ✕ Runtime 三端鏡像同源同步
