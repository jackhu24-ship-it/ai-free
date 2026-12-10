# PHANToM Grid :: 雲端知識庫與 Google 雲端硬碟母庫同步架構規範 (STD-CLOUD-SSOT-SYNC)
> **手冊版本**: `v1.0.0-SOVEREIGN`  
> **制定依據**: 最高統帥 Jack Hu (霸丸哥) 親裁立憲・Rule 122 雲端知識庫與母庫同步架構  
> **母庫真身根目錄**: `G:\我的雲端硬碟\260803_opencode\`  

---

## ☁️ 一、核心架構設計 (Core Architecture)
為「戰略與立憲大腦（雲端真理源）」建立一套高可靠、具備版本控制與防禦機制的雲端知識庫與 Google 雲端硬碟母庫同步架構：
1. **唯一真理源 (SSOT) 定位**：
   - 雲端硬碟母庫（`G:\我的雲端硬碟\260803_opencode\`）作為原始資產的儲存核心。
   - NotebookLM 則作為動態向量索引與檢索核心。
2. **雙向對齊機制 (Bidirectional Alignment)**：
   - **上行（Local to Cloud）**：本機沙盒（LAW-ENG-09 / NVMe）產出的白皮書、算子日誌與壓測報告，經閘道驗證全綠後，自動加密上傳至雲端母庫特定路徑。
   - **下行（Cloud to Knowledge Base）**：雲端母庫的變更觸發 NotebookLM 進行自動同步與向量索引更新，確保戰略大腦隨時掌握最新真理源。

---

## 🗂️ 二、資料夾結構規範（`260803_opencode/`）
```
G:\我的雲端硬碟\260803_opencode\
├── 01_Constitution/          # 全域架構立憲與核心規範 (AGENTS.md / 全域法典)
├── 02_Whitepapers/           # 四圖一表技術白皮書 (SPEC-First 規格書庫)
├── 03_Operations_Logs/       # 本機沙盒回傳之壓測與執行日誌 (WORM 審計憑證)
└── 04_Sync_Registry/         # 暫存器過河卒子律之狀態快照 (State Snapshots)
```

---

## ⚙️ 三、運作細節與同步規則 (Operation & Sync Rules)

### 1. 暫存器過河卒子律（State Synchronization Protocol）
- **狀態一致性**：本機沙盒在執行關鍵運算或壓測前後，必須將關鍵狀態快照寫入 `04_Sync_Registry/`。
- **不可逆確認**：雲端大腦接收到狀態快照後，進行 SHA-256 校驗碼（Checksum）比對，確認無誤後才更新雲端知識庫的索引權杖。

### 2. 衝突解決策略（Conflict Resolution）
- **雲端優先原則（Cloud Precedence Invariant）**：若發生同時修改衝突，以「雲端立憲大腦」的記錄為最終依據（SSOT），本機端需自動進行狀態回滾與重新同步。
- **版本留存（Version Archive）**：所有被覆蓋的舊版本將自動歸檔至歷史紀錄區，確保 100% 可追溯性與審計鏈完整。
