# 🏛️ PHANToM Grid 雙大腦架構與雲端母庫同步規範白皮書
> **Document Version**: `v1.0-Sovereign`  
> **Author**: Solo HITL Sovereign (Jack Hu / 霸丸哥) & Central Command Secretariat (小米、小小米)  
> **Target Repository**: `G:\我的雲端硬碟\260803_opencode\`  
> **Security Clearance**: ASIL-D / LAW-ENG-09 WORM COMPLIANT  

---

## 一、 核心架構定位與雙軌分工原則
在 PHANToM Grid 的多模組主權架構中，系統採用「雲端戰略立憲大腦」與「本機前線作戰沙盒」的雙軌分工體系，確保全域真理源（SSOT）與高頻本機運算的完美平衡：

```
                      【PHANToM Grid 雙大腦雙軌架構拓撲】
                                       │
    ┌──────────────────────────────────┴──────────────────────────────────┐
    ▼                                                                     ▼
【P0 級別：雲端戰略與立憲大腦 (Cloud Brain)】                          【P1 級別：本機前線作戰小腦 (Edge Brain)】
─────────────────────────────────────────────                         ─────────────────────────────────────────────
• 組成：Gemini ✕ NotebookLM 知識庫 ✕ Google 雲端硬碟母庫。              • 組成：本機鏡像沙盒（LAW-ENG-09）✕ Rust 算子 ✕ Ollama 模型。
• 職責：全域架構立憲、四圖一表白皮書生成、跨領域賽事總指揮、             • 職責：平行壓測、車規網表運算、離線聊天與看圖視覺推論。
  維護單一真理源 (SSOT) 與跨會話永生記憶。                              • 防禦：顯存隔離、非阻塞非同步佇列與 2-Pass ZDR 實體抹除。
```

```mermaid
flowchart TD
    subgraph CLOUD_SSOT ["☁️ 雲端戰略與立憲大腦 (P0 級別 / G:\\我的雲端硬碟\\260803_opencode\\)"]
        direction TB
        C1["🧠 Gemini ✕ NotebookLM 知識庫"]
        C2["📜 01_Constitution & 02_Whitepapers (立憲真理源)"]
        C3["🎖️ 跨領域賽事總指揮 ✕ 跨會話永生記憶"]
    end

    subgraph BRIDGE ["🌉 暫存器過河卒子交接通道 (04_Sync_Registry/)"]
        direction TB
        B1["🚀 本地單元閉環全綠驗收 (ALL PASS)"]
        B2["🛡️ SHA-256 Checksum 不可逆比對確認"]
        B3["⚖️ 衝突解決：雲端優先原則 (Cloud SSOT Precedence)"]
    end

    subgraph LOCAL_SANDBOX ["💻 本機前線作戰小腦 (P1 級別 / LAW-ENG-09 C:\\ NVMe)"]
        direction TB
        L1["⚡ Rust 算子 (微秒確定性 / 網表壓降 / 50GB 熔斷)"]
        L2["👁️ Ollama 模型 (離線對話 / 多模態看圖推論)"]
        L3["🛡️ 顯存隔離 ✕ Tokio 非同步非阻塞 Worker ✕ 2-Pass ZDR"]
    end

    CLOUD_SSOT -->|工單下發| LOCAL_SANDBOX
    LOCAL_SANDBOX --> B1 --> B2 -->|狀態快照同步| CLOUD_SSOT
    B3 -.->|修改衝突時自動回滾| LOCAL_SANDBOX
```

---

## 二、 本機雙子大腦（Rust ✕ Ollama）分流與資源防護規範
為防止本機端硬體資源衝突，本機作戰小腦內部實施嚴格的「勞逸結合與顯存隔離」鐵律：

### 1. Rust 端（快肌肉、高效能運算與壓測）
- **職責定位**：專責高頻車規網表運算、平行壓測（Stress Testing）與無 GC 確定性邊緣運算。
- **OOM 熔斷防護**：實作 `RustStressOOMGuardKernel`，當 RAM/VRAM 配置超出安全閥值（預設 RAM $\le 16\text{ GB}$、VRAM $\le 20\text{ GB}$）或電壓降 $> 0.50\text{V}$ 時，自動觸發硬熔斷並執行 2-Pass 實體記憶體清零（`0xAA` $\to$ `0x00`），殘留精確判定為 **`0.00 MB`**。

### 2. Ollama 端（慢思考、多模態視覺與交談）
- **職責定位**：專責離線中文/英文聊天對話及多模態視覺（看圖推論）任務。
- **執行邊界**：影像張量轉換與視覺預處理統一交由 Ollama API 處理，絕對不讓 Rust 直接介入影像轉檔，避免複雜度過高導致執行緒崩潰。

### 3. 非同步異步隔離 (Async Non-Blocking Worker)
- 透過 Tokio 異步執行環境，將 Ollama 的低頻視覺請求設為獨立背景 Worker，強制配置 5000ms 逾時熔斷，確保微秒級（$\le 1.85\mu\text{s}$）的 Rust 高頻壓測不會被緩慢的視覺回應所阻塞。

---

## 三、 雲端知識庫與 Google 雲端硬碟母庫同步架構

### 1. 資料夾結構規範 (`260803_opencode/`)
```
G:\我的雲端硬碟\260803_opencode\
├── 01_Constitution/          # 全域架構立憲與核心防禦規範
├── 02_Whitepapers/           # 四圖一表技術白皮書與架構圖解
├── 03_Operations_Logs/       # 本機沙盒回傳之壓測與執行收執
└── 04_Sync_Registry/         # 暫存器過河卒子律之狀態快照
```

### 2. 暫存器過河卒子律 (State Synchronization Protocol)
- 本機沙盒在進行關鍵運算或任務切換前後，必須透過交接口令將進度推入暫存器，並以原子級同步寫回雲端母庫（G 槽），確保本機與雲端神經 100% 絕對對齊。
- 雲端大腦接收到狀態快照後，進行 SHA-256 Checksum 校驗碼比對，確認無誤後才更新雲端知識庫的索引權杖。

### 3. 雲端優先與版本回溯機制 (Conflict Resolution)
- 若發生同時修改衝突，以「雲端立憲大腦」記錄為最終真理源（Cloud SSOT Precedence），本機端自動進行狀態回滾與重新同步。
- 所有被覆蓋的舊版本均自動歸檔至歷史紀錄區，確保 100% 可追溯性。

---

## 四、 啟動與切換標準防呆口令

| 口令情境 | 官方標準指令語句 | 觸發動作與權限管轄 |
| :--- | :--- | :--- |
| **【雲端大腦啟動】** | `【雲端總部】生成白皮書 / 執行架構立憲` | 用於專案總體立憲、架構推演、生成白皮書、四圖一表與 WORM 審計。 |
| **【本機沙盒啟動】** | `【本機沙盒】執行 Rust 算子 / 啟動壓測` | 用於執行高效能 Rust 算子、Ollama 離線推論與 LAW-ENG-09 沙盒壓測。 |
| **【暫存器交接】** | `「小米，將本機進度推入暫存器，交由雲端大腦接管！」` | 執行本機沙盒狀態快照 SHA-256 固化，原子寫回 `04_Sync_Registry/` 並同步母庫。 |
