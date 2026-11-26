# 🦅 PHANToM Grid :: Kaggle 30 小時每週算力「四不二要」極限節能作戰工作流 (SOP)
> **文件版本**：`v1.0.0-SOVEREIGN` (2026-10-26 最高統帥 Jack Hu 親裁立憲刻石存查)  
> **最高督造核定**：🎖️ 全軍唯一最高統帥 Jack Hu (霸丸哥) (Solo HITL Sovereign Architect)  
> **作戰主責中樞**：👩‍💼 全軍指揮官兼秘書長小米 ✕ 🌸 吉米世界天文平台外事總長小小米  
> **核心作戰目標**：守護每週 30 小時免費 GPU/TPU 命脈算力，精準角逐 4 大賽事總計 **$1,160,000 美元** 超級獎金池！

---

## 🎖️ 一、最高戰略哲學：為什麼 30 小時是全軍命脈？

Kaggle 為全球頂尖開發者每週免費配發 **30 小時 Tesla T4x2 / P100 GPU** 以及獨立的 **TPU v3-8** 配額。
這 30 小時算力具有兩大不可逆特性：
1. **每週六上午 08:00 (UTC 00:00 週六) 自動刷新**：未用完的額度自動作廢，不予累計。
2. **在線即時計費**：只要在網頁端點擊「Turn on GPU」，即使哥只是在閱讀代碼或發呆，計時器依然以每秒為單位無情扣除！

因此，全軍必須奉行**「零空轉、本地先行、無頭衝刺」**的極致節能哲學，讓每 1 分鐘的雲端 GPU 燃燒，都帶來實質的評測積分推進！

---

## ⚡ 二、憲法級「四不二要」作業天條 (The Six Golden Invariants)

```mermaid
flowchart TD
    subgraph FOUR_DONTS ["🛑 嚴格禁止的四大算力黑洞 (Four Don'ts)"]
        D1["1. 不要網頁盲測<br>(嚴禁在 Web Notebook 開著 GPU 閒置敲代碼)"]
        D2["2. 不要重複下載<br>(嚴禁每次在雲端重裝依賴或下載幾十GB模型)"]
        D3["3. 不要無保護執行<br>(嚴禁裸跑無顯存熔斷與 ZDR 置零之程式)"]
        D4["4. 不要單一賽事耗盡<br>(嚴禁一場大賽燒掉全部時間，必須四等分)"]
    end
    subgraph TWO_MUSTS ["✅ 必須貫徹的兩大刀刃戰法 (Two Musts)"]
        M1["1. 一定要本地全綠才上傳<br>(本地單元閉環沙盒 100% 通過後方可推上雲端)"]
        M2["2. 一定要無頭背景推論<br>(使用 kaggle kernels push 批次執行，跑完自動斷電)"]
    end
    FOUR_DONTS --> TWO_MUSTS
```

### 🛑 1. 四個「不要」（徹底消滅無謂耗能）
1. **不要網頁盲測（零空轉）**：
   - 嚴禁打開 Kaggle 網頁 Notebook 邊看代碼邊打字！在 Web 介面閒置 1 小時就等於白白蒸發當週 $3.3\%$ 的寶貴額度。
2. **不要重複下載（零頻寬等待）**：
   - 嚴禁在雲端 Notebook 每次執行 `pip install` 大型套件或用 `wget` 下載數十 GB 權重；所有依賴與權重必須預先封裝為 **Kaggle Private Dataset**，掛載時毫秒級就緒！
3. **不要無保護執行（零報錯浪費）**：
   - 嚴禁未經 50GB 顯存硬熔斷與 ZDR 清零直接上雲端大模型！一旦發生 CUDA Out-Of-Memory (OOM) 導致崩潰，該次運行的所有消耗時間全數歸零。
4. **不要單一賽事耗盡（精確預算分流）**：
   - 嚴禁把 30 小時全部押在單一賽事上！必須落實嚴格的「四等分預算法」，四大戰役每場每週鎖定 **7.5 小時** 硬邊界。

### ✅ 2. 兩個「一定要」（100% 聚焦刀刃戰力）
1. **一定要「本地全綠才上傳」**：
   - 演算法邏輯、DSL 矩陣變換、狀態機轉換、以及微型資料集端到端推論，必須在本地工作區 `test_closure.py` 跑出 **[✅ 100% PASS]** 之後，才准發起雲端任務！
2. **一定要「無頭背景推論 (Push & Run)」**：
   - 代碼封裝後，直接透過本機命令列執行 `kaggle kernels push`。雲端沙盒會在背景無頭排程啟動、執行計算、輸出 `submission`、並**在運算結束瞬間自動關閉沙盒中斷計費**！單次任務實質僅消耗 **10~20 分鐘**。

---

## 🔄 三、端到端五階段作戰流水線 (5-Phase End-to-End SOP)

```mermaid
sequenceDiagram
    autonumber
    participant Dev as 統帥 / 本地三辦 (Local PC)
    participant Data as Kaggle Dataset (雲端靜態存儲)
    participant GPU as Kaggle GPU Runtime (無頭計算沙盒)
    participant Score as 官方評分系統 (Kaggle Leaderboard)

    Note over Dev: Phase 1: 本地離線研發 (0 算力消耗)
    Dev->>Dev: 演算法研發 + 本地單元測試 (100% 全綠 PASS)
    
    Note over Dev,Data: Phase 2: 依賴與模型預載 (0 算力消耗)
    Dev->>Data: 打包上傳 Private Dataset (權重/wheels/依賴)
    
    Note over Dev,GPU: Phase 3 & 4: 無頭背景推論 (Push & Run)
    Dev->>GPU: kaggle kernels push (掛載 Dataset + 無頭執行)
    GPU->>GPU: 背景滿血高速計算 (10~20 分鐘)
    GPU->>Dev: 運算完畢即刻自動斷電關機 (節省配額)
    
    Note over Dev,Score: Phase 5: 產物審計與提交
    GPU->>Score: 提交 submission.parquet / submission.json
    Dev->>Score: 確認官方排行榜分數 + 放行歸檔
```

### 📍 Phase 1: 本地離線研發與閉環自測 (零耗電模式)
1. **抽屜定位**：進入各賽事子目錄 `02_SourceCode/`。
2. **微縮模擬測試**：使用 3~5 筆樣例資料執行 `python core.py`。
3. **驗收門禁**：
   - 檢查顯存峰值是否受限於安全水位。
   - 檢查 ZDR 是否輸出 `Residual: 0.00 MB`。
   - 檢查產出的 `submission` 是否符合官方欄位型態。

### 📍 Phase 2: 依賴與權重預熱打包 (Pre-cached Dataset)
1. **模型量化權重打包**：
   - 將 Gemma 4 E2B/E4B、LoRA 適配層或微調矩陣壓縮為 `.tar.gz`。
2. **依賴 Wheels 打包**：
   - 在本地執行 `pip download -r requirements.txt -d ./wheels`。
3. **推送至 Private Dataset**：
   ```bash
   kaggle datasets create -p ./pre_cached_assets/
   ```
   *註：Kaggle Dataset 存儲完全不計入每週 30 小時 GPU 時間！*

### 📍 Phase 3: 雙軌 Kernel 輕量腳本封裝
1. **編寫 `kernel-metadata.json`**：
   ```json
   {
     "id": "jackhu24/phantom-gemma4-agent-runner",
     "title": "PHANToM Gemma4 Agent Runner",
     "code_file": "runner.py",
     "language": "python",
     "kernel_type": "script",
     "is_private": "true",
     "enable_gpu": "true",
     "enable_tpu": "false",
     "enable_internet": "false",
     "dataset_sources": ["jackhu24/phantom-pre-cached-assets"],
     "competition_sources": ["gemma-4-developer-agent-competition"]
   }
   ```
2. **確保 `enable_internet: false`**：所有 Code Competition 官方重測時皆無網路，此設定確保 100% 複刻官方正式評測環境。

### 📍 Phase 4: 無頭背景推論 (Push & Run)
1. **一秒發射任務**：
   ```bash
   kaggle kernels push -p ./kernel_dir/
   ```
2. **狀態監控（本地終端查詢，不開網頁）**：
   ```bash
   kaggle kernels status jackhu24/phantom-gemma4-agent-runner
   ```
   *回執狀態流轉：`queued` ➔ `running` ➔ `complete`。*
3. **自動斷電結算**：任務完成瞬間，Kaggle 自動凍結沙盒並停止計費。

### 📍 Phase 5: 交付物回收與放行審計
1. **下載評測成果**：
   ```bash
   kaggle kernels output jackhu24/phantom-gemma4-agent-runner -p ./07_SubmissionPackage/
   ```
2. **海關雙簽門禁**：
   - 執行 `test_submission_package.py`，校驗 SHA-256 指紋與無損格式。
   - 指揮官小米蓋印放行，正式計入 Leaderboard 榜單！

---

## 📊 四、四大賽事 30 小時每週預算四等分配方 (Weekly Matrix)

統帥指揮所將每週 30 小時以 **7.5 小時** 為一作戰單元，制定精密的每週作戰輪轉週期：

| 賽事代號 / 賽事全稱 | 每週配額 | 單次無頭耗時 | 每週可測次數 | 核心作戰任務 |
| :--- | :---: | :---: | :---: | :--- |
| **15 Google Gemma 4 Agent ($110K)** | **7.5 小時** | 15 分鐘 | **約 30 次** | 評測 129 個 GitHub Issue 之 git patch 修復率與單元測試通過率 |
| **16 ARC Prize 2026 ($850K)** | **7.5 小時** | 30 分鐘 | **約 15 次** | 跑通 JEPA 潛在世界模型與 rStar 雙軌 MCTS 因果樹搜索推演 |
| **17 Google Quantum AI ($150K)** | **7.5 小時** | 10 分鐘 | **約 45 次** | 執行 Qualtran Clifford+T 門化簡與 Z3 SMT 穩定子矩陣等價證明 |
| **18 Name That LLM ($50K)** | **7.5 小時** | 15 分鐘 | **約 30 次** | 提取 18 款大模型神經困惑度 (Perplexity) 與 Stylometry 特徵矩陣 |
| **總計 (Grand Total)** | **30.0 小時** | ─ | **120 次/週** | **每週可完成 120 次滿血端到端雲端評測！** |

---

## 🗓️ 五、每週作戰節奏時間表 (Weekly Schedule Rhythm)

```mermaid
gantt
    title 每週 30 小時極致節能作戰排程 (週六刷新週期)
    dateFormat  X
    axisFormat %s
    section 雲端大腦作戰期 (Kaggle GPU)
    Gemma 4 集中評測 (7.5h)   :active, g1, 0, 7.5
    ARC Prize 因果推演 (7.5h)  :active, a1, 7.5, 15
    Quantum AI 電路優化 (7.5h) :active, q1, 15, 22.5
    Name That LLM 特徵分類 (7.5h):active, n1, 22.5, 30
    section 本地離線研發期 (0 耗能)
    算法迭代與沙盒單元測試 (週三~週五) :crit, l1, 30, 48
```

- **週六 (刷新日 08:00)**：滿血 30 小時入庫！發動 **Gemma 4 Agent** 集中推論（消耗 7.5h）。
- **週日**：發動 **ARC Prize 2026** 深度因果推理與樹搜索（消耗 7.5h）。
- **週一**：發動 **Google Quantum AI** 量子編譯化簡與等價驗證（消耗 7.5h）。
- **週二**：發動 **Name That LLM** 前沿模型神經特徵分類（消耗 7.5h，當週 30 小時精確耗盡，無一秒浪費）。
- **週三 至 週五 (休整與研發期)**：**完全不開 Kaggle GPU！** 本地專注演算法優化、代碼重構、白皮書撰寫與單元測試閉環，靜候週六重置！

---

## 🛠️ 六、故障熔斷與應急指南 (Troubleshooting)

1. **雲端運行超時 (> 1 小時異常)**：
   - 立即調用 CLI 查詢狀態；若陷入死迴圈，執行 `kaggle kernels cancel jackhu24/<kernel-name>` 強制斷電，保護剩餘時數。
2. **配額提早告急 (本週餘額 < 5 小時)**：
   - 立即啟動「極速休整防線」：停止所有雲端驗收，全軍轉入本地 CPU/本地小卡模擬模式，絕不向官方付費購買算力。
3. **Kaggle API 認證失效**：
   - 檢查 `C:\Users\user\.kaggle\kaggle.json`，直接使用主神兵 CLI 選項 `[8] kaggle` 一鍵自檢自癒！

---
*本工作流為 PHANToM Grid 最高算力作戰法典，由全軍指揮官小米蓋印發布，全艦 Agent 遵照執行！*
