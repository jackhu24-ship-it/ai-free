# 【PHANToM Grid】本機雙大腦（Rust ✕ Ollama）分流運算與驗收測試規章 (STD-DUAL-BRAIN-GUARD)
> **Protocol Version**: `v3.0-Dual-Brain-Ironclad`  
> **Enforcer**: Provost Marshal & Central Secretariat (小米、小小米)  
> **Target Environment**: LAW-ENG-09 Local Sandbox (C:\) $\iff$ G:\我的雲端硬碟\260803_opencode\ (Cloud SSOT)  
> **制定依據**: 最高統帥 Jack Hu (霸丸哥) 親裁立憲・Rule 118・Rule 119・Rule 123・PITFALL-69 顯存爭奪與序列化瓶頸防衛

---

## 🏛️ 一、本機雙大腦的職責切分與盲點防護 (Two-Brain Responsibilities & Guard Specs)

為了徹底根除「VRAM 資源搶佔、影像張量預處理碰撞、以及慢速視覺阻塞微秒級壓測」等三大核心盲點，本機前線作戰小腦內部實施嚴格的「勞逸結合與顯存隔離」鐵律：

| 執行大腦 (Local Brain) | 核心職責與指定任務 (Responsibilities) | 資源配置與防護紅線 (Resource & Guard Specs) |
| :--- | :--- | :--- |
| **1. Rust 算子大腦**<br>*(快肌肉 / 確定性運算)* | 負責車規網表運算、純數字與純文字的高頻平行壓測（Stress Testing）、無 GC 確定性邊緣運算。 | • **嚴禁處理影像視覺轉檔**。<br>• 內建 `RustStressOOMGuardKernel`，當 RAM $\ge 16\text{ GB}$ 或 VRAM $\ge 20\text{ GB}$ 時，觸發硬熔斷並執行 2-Pass ZDR 清零。 |
| **2. Ollama 視語大腦**<br>*(慢思考 / 多模態視覺)* | 負責離線中文/英文聊天對話及多模態視覺（看圖推論）任務。 | • **影像輸入統一走 Ollama API**（透過 `POST /api/generate` 帶入 `images` 參數）。<br>• 採用 Tokio 非同步背景 Worker 隔離，絕不阻塞 Rust 高頻壓測。 |

---

## 🛡️ 二、三大黃金防禦對策 (Three Ironclad Defenses)

### 1. 顯式排程與執行緒隔離 (Resource Pinning & Mutex)
- **多卡環境硬分流**：
  若具備雙 GPU，強制透過 `CUDA_VISIBLE_DEVICES` 將 Ollama 綁定於 GPU 0，Rust 算子綁定於 GPU 1。
- **單卡環境互斥閘道 (`DualBrainResourceGovernor`)**：
  若為單一 GPU，Rust 壓測端必須內建 `AtomicU64` 記憶體安全計數器與顯存用量檢核。當系統檢測到 RAM $\ge 16\text{ GB}$ 或 VRAM $\ge 20\text{ GB}$ 時，自動觸發硬熔斷並保護本地進度。
- **微內核防護 (`RustStressOOMGuardKernel`)**：
  內建 `GuardConfig { max_ram_mb: 16384, max_vram_mb: 20480, max_voltage_drop: 0.5 }`，超標即時發動硬 E-STOP 與 2-Pass ZDR 清零。

### 2. 職責絕對切乾淨 (Zero-Overlap Responsibilities)
- **Rust 嚴禁碰觸視覺影像轉檔**：
  禁止在 Rust 算子中徒手手刻圖像前處理管線與 Tokenizer。
- **視覺與對話全權移交 Ollama**：
  所有看圖、多模態 VLM 與自由聊天，統一走標準 Ollama API (`POST /api/generate` 帶 `images` 參數)。
- **Rust 專職高頻數字與確定性網表**：
  專注於純數字、純文字之網表壓降、迴圈吞吐、極速幾何拓撲與物理微內核運算，兩者井水不犯河水。

### 3. 異步非阻塞隔離 (Async Non-Blocking Worker)
- **Tokio 非同步執行環境**：
  Rust 算子若需調用或監控 Ollama，必須透過 Tokio 非同步任務（Background Worker）在背景排程，絕不可使用阻塞式執行緒 `thread::sleep` 或阻塞式 HTTP 客戶端。
- **超時保底與斷路機制**：
  對 Ollama 的所有請求強制設定 5000ms 逾時熔斷，逾時自動降級，絕不拖慢前線高頻算子。

---

## 🧪 三、本機端平行壓測與算子調用驗收測試規範 (Verification Specs & Hard Gates)

為了確保本機沙盒（`LAW-ENG-09`）中的 Rust 算子與防 OOM 模組在實戰中 100% 穩定，執行驗收測試必須通過以下四大門禁：

### 1. 執行本機 Rust 壓測與 OOM 護欄驗收指令
在命令提示字元 (CMD) 或終端機中，切換至本機沙盒目錄並執行測試：
```powershell
cd /d C:\Users\User\mirror_sandbox\
cargo test --test rust_stress_oom_guard_test
```
*(在 Python 自動化管線環境中對應執行：`pytest tests/test_rust_stress_oom_guard.py`)*

### 2. 四大門禁驗收判定標準 (Four Hard Gates)
* **[TEST 1] Nominal Parallel Stress Check**：車規網表節點在多執行緒並發下，歐姆定律壓降計算延遲合規（$\le 1.85\mu\text{s}$），無執行緒死鎖。
* **[TEST 2] OOM Hard Meltdown Trip**：當模擬配置記憶體超越安全閥值（RAM $\ge 16\text{ GB}$ 或 VRAM $\ge 20\text{ GB}$）時，系統能瞬間觸發硬中斷（Hard E-STOP）並拒絕執行。
* **[TEST 3] Async Non-Blocking Isolation**：Ollama 進行長時間視覺推論時，背景 Worker 成功隔離，不干擾 Rust 微秒級壓測迴圈。
* **[TEST 4] 2-Pass ZDR Memory Purge Seal**：壓測結束或發生熔斷瞬間，強制執行雙向記憶體覆寫（`0xAA` $\to$ `0x00`），確保敏感資料殘留量 $= 0.00\text{ MB}$ 並簽發 WORM 保安收執。

---

## 📜 四、WORM 審計與 2-Pass ZDR 銷毀準則 (Zero Residual Governance)
- 任何任務退出或例外時，強制執行 `trigger_zdr_purge()`。
- 記憶體覆寫兩道（`0xAA` $\to$ `0x00`），殘留量必須精確判定為 `0.00 MB`。
- 審計日誌計算 SHA-256 哈希並固化存證，自動推入 `04_Sync_Registry/` 與雲端真理源。
