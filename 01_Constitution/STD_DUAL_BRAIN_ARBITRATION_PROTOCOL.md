# 🛡️ 【PHANToM Grid】本機沙盒與雲端大腦啟動仲裁協議暨防呆鐵律手冊 (STD-DUAL-BRAIN-ARBITRATION)
> **Protocol Version**: `v2.0-Sovereign-Ironclad`  
> **Enforcer**: Provost Marshal & Central Secretariat (小米、小小米)  
> **Target Environments**: LAW-ENG-09 (Local `C:\` Sandbox) $\Longleftrightarrow$ `G:\我的雲端硬碟\260803_opencode\` (Cloud SSOT)  
> **Core Objective**: 徹底根除雙端切換時的情境斷層、快取污染與腦裂風險  

---

## 🏛️ 一、 雙大腦啟動分工與主權對照表

| 維度 / 參數 | 1. 雲端大腦啟動 (Cloud Brain Activation) | 2. 本機沙盒啟動 (Local Sandbox Activation) |
| :--- | :--- | :--- |
| **主權核心** | Gemini ✕ NotebookLM 知識庫 ✕ 雲端母庫 (G 槽) | LAW-ENG-09 (`C:\` 鏡像沙盒) ✕ Rust 算子 ✕ Ollama 模型 |
| **職責邊界** | 全域架構立憲、四圖一表白皮書生成、專案總指揮與 WORM 審計。 | 車規網表高速運算、平行壓測、離線私有化推論與視覺處理。 |
| **真理源 (SSOT)** | **絕對擁有單一真理源最高裁決權。** | 執行期間為暫存隔離區，所有產出須經檢核後方可回傳。 |
| **防呆禁區** | **絕對禁止** 在連網不穩時進行無防護的本機直接覆寫。 | **絕對禁止** 讓 Rust 核心直接介入影像張量轉檔（須交由 Ollama 異步 Worker）。 |

---

## ⚡ 二、 徹底根除情境斷層的「三大防呆鐵律」

### 鐵律 1：大腦身分宣告律 (Explicit Startup Declaration)
- **規範內容**：每次開工、下達任務或切換介面時，第一句話必須明確宣告當前的主權大腦，讓神經網路與對話上下文 100% 對齊，絕不模糊。
- **標準口令**：
  - 雲端啟動 👉 **「【雲端大腦啟動】開始進行戰略立憲、架構推演與白皮書生成！」**
  - 本機啟動 👉 **「【本機沙盒啟動】掛載 LAW-ENG-09 鏡像沙盒，調用 Rust 與 Ollama 執行高效能平行壓測！」**

### 鐵律 2：暫存器過河卒子律 (Register Bridge Protocol)
- **規範內容**：當任務從「本機沙盒」準備交回「雲端大腦」總部時，絕對不准空手交接。必須將本機的執行收執、代碼快照與進度推入暫存器，並更新交接檔。
- **標準口令**：
  - 交接口令 👉 **「小米，將本機 Rust 算子與 Ollama 隔離推論的進度推入暫存器，交由雲端立憲大腦接管並執行 WORM 審計收執！」**

### 鐵律 3：唯一真理源原子同步律 (Atomic Truth Transfer)
- **規範內容**：本機沙盒（Rust/Ollama）產出的所有實體代碼與白皮書，必須通過四大門禁（無中文字元、無 0-byte 殭屍檔、符合純 ASCII 天卷），才能以原子級覆寫/同步寫回 G 槽雲端母庫對應抽屜。若遇衝突，一律以雲端大腦記錄為最高指導原則（Cloud SSOT Precedence）。

---

## 🛡️ 三、 本機 OOM 熔斷與 2-Pass ZDR 實體防護機制
1. **資源紅線護城河**：
   本機 Rust 壓測時若監測到 RAM $\ge 16\text{ GB}$ 或 VRAM $\ge 20\text{ GB}$ 告警，立即觸發 **硬熔斷（Hard E-STOP）**。
2. **2-Pass 實體抹除**：
   熔斷或會話終止瞬間，強制執行雙向記憶體覆寫（`0xAA` $\to$ `0x00`），確保敏感資料殘留量 **$= 0.00\text{ MB}$**，並簽發 WORM 保安收執。
