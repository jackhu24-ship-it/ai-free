# PHANToM Grid 系統工程法典與落地規章（終極法定版）

> **最高立憲聲明**：  
> 本法典為 PHANToM Grid 最高工程基本法，適用於全體辦公室（第一辦公室治理審計、第二辦公室基建排程、第三辦公室神經算子）與頂層認知大腦（Gemini Platform）。  
> 未經霸丸總指揮官雙邊多簽審查不得任意更動。

---

## 規章一：環境邊界與單一真理路徑鎖定規章（Directory & Boundary Statute）

### 1.1 唯一主根目錄公理
- 全系統所有原始碼、規格書、設定檔與產物，唯一主根目錄絕對鎖定於：  
  `G:\我的雲端硬碟\260803_opencode\`（戰鬥鏡像：`C:\260728-code\`，開工 SHA-256 校驗一致）。
- 嚴禁在主根目錄外建立散落資料夾，禁止隨機存放任何檔案，100% 死守 Zero-Desktop 零桌面污染原則。

### 1.2 八大地基法定歸放原則
1. `docs/`：白皮書總綱（`PHANTOM_GRID_SYSTEM_WHITEPAPER.md`）、法典規章（`PHANTOM_GRID_STATUTES.md`）、單模四圖一表規格（`docs/spec/`）、陸空架構全景書（`GEMINI_BRAIN_LOCAL_OFFICES_ARCHITECTURE.md`）與最新戰況備忘錄（`SYSTEM_STATUS_LATEST.md`）。
2. `src/`：核心算子（`engine/`）、模型（`models/`）、防護（`guards/`）、排程管線（`pipelines/`）與治理（`governance/`）。
3. `tests/`：單元驗收測試與端到端終極壓測（`run_ultimate_e2e_benchmark.py`）。
4. `configs/`：任務規格檔（`task_spec.yaml`）與全域超參數，嚴禁硬編碼（No Hardcoding）。
5. `scripts/`：自動化維護、Phase 0 安裝自檢程序（`install_brain_bridge.py`）與大腦雙向橋接樞紐（`brain_bridge.py`）。
6. `artifacts/` & `logs/`：ZDR 物理銷毀審計指紋庫（`logs/audit/`）與執行紀錄。
7. `tools/`：影片逆向輔助與生態工具鏈。
8. 根目錄主神兵入口：`phantom_cli.py` / `phantom.bat` / `phantom.ps1`（全軍統治級單一命令列權杖）。

---

## 規章二：五階全生命週期防禦合約規章（Lifecycle Defense Statute）

任何演算法模組或推論管線，必須完整穿戴 Phase 0 至 Phase 4 五階裝甲，缺少任一階段視為未完工：

| 生命週期階段 | 核心規條與約束閾值 | 算子防禦動作 | 異常攔截與 Fallback |
| :--- | :--- | :--- | :--- |
| **Phase 0: Bootstrap<br>(冷啟動自癒)** | Python $\ge 3.10$；`google-genai`/`pyyaml`/`requests` 就緒；`GEMINI_API_KEY` 安全隔離；狀態基底完整。 | 執行 `phantom 2`（或 `install_brain_bridge.ps1`）。 | 1 秒端到端 Live Ping 驗收，回傳 `ALL SYSTEMS GO` 方可放行，否則阻斷啟動。 |
| **Phase 1: Ingress<br>(輸入檢驗)** | 旋轉矩陣滿足 $\det(R)=1.0 \pm 10^{-4}$；四元數滿足 $\|q\|=1.0 \pm 10^{-5}$；張量禁止包含 NaN / Inf。 | 執行正交投影校正（SVD 投影）。 | 拋出 `ValueError` 合約異常，阻斷非流形數據接入。 |
| **Phase 2: Staging<br>(顯存池化)** | 嚴禁在去噪迴圈內執行 `cudaMalloc`（Zero-Allocation 零動態配置）；顯存達 35GB 發出預警。 | 強制複用預分配靜態緩衝池（Static Buffer Pool）。 | 啟用動態 Chunk 分塊降採樣。 |
| **Phase 3: Compute<br>(阻尼與熔斷)** | 幀間測地曲率 $\kappa \le 0.08$；GPU 單卡/集群顯存極限水位 $< 50.0\text{ GB}$。 | $\kappa > 0.08$ 時強制介入 1.35x 剛性抗震阻尼平滑。 | 顯存 $\ge 50\text{GB}$ 立即觸發 `CIRCUIT_BREAKER_TRIPPED` 跳閘熔斷，阻斷 OOM。 |
| **Phase 4: Governance<br>(銷毀與審計)** | 中介暫存張量離開計算區前必須原地物理清零；殘留絕對值嚴格等於 0.0。 | 底層調用 `.detach().zero_()` 覆寫抹除，標記 SHA-256 指紋。 | 殘留量 $> 0.0$ 視為洩漏，審計未通過，阻斷交付。 |

---

## 規章三：雙軌研發與 Git 封版閉環規章（Spec-First & Freeze Statute）

收到新需求、新單據或開發新模組時，必須嚴格依照以下閉環執行：

1. **研發雙軌推進原則**：
   - **研發模式（攻）**：放寬熔斷合約、保留梯度與除錯特徵，實測演算法可行性與數值漂移極限值。
   - **生產模式（守）**：回填真實測得之數值閥值，披掛 Phase 0~4 五階裝甲，列裝進正式推論管線。
2. **四圖一表先行標準（Spec-First）**：
   - 代碼動工前，必須由大腦或工程師在 `docs/spec/` 產出白皮書（圖一拓撲、圖二時序、圖三狀態機、圖四邊界隔離、表一防禦矩陣）。
3. **單元驗收全綠燈標準**：
   - 必須跑過四大驗收任務：TASK 1 黃金路徑、TASK 2 阻尼介入、TASK 3 熔斷邊界、TASK 4 ZDR 銷毀與 SHA-256 簽名。終端機必須印出 `[ ALL TASKS PASSED - PRODUCTION READY ]`。
4. **三位一體 Git 封版凍結標準**：
   - 驗收通過後，必須將「原始碼（Code）+ 規格設定（Spec YAML）+ 驗收腳本（Tests）」綁定在同一筆 Commit 同步提交：
     ```powershell
     git add src/... tests/... configs/... docs/...
     git commit -n -m "feat(<module>): implement <name> [PRODUCTION READY]"
     ```
   - 同步更新白皮書總綱與最新現況備忘錄，並 100% 同步回流 G 槽真身金庫。

---

## 規章四：頂層認知大腦與陸空分工立憲規章（Rule 27 陸空分工基本法）

> 🎯 **「動腦出規格、找方向、審異常 ➔ 找 Gemini 平台大腦」**  
> ⚡ **「算矩陣、跑顯卡、守顯存 ➔ 交給本地三辦」**

### 4.1 四大法定調度時機（何時必須呼叫 Gemini 平台大腦）
1. **新任務起點與語意轉化**：將模糊口令翻譯為剛性物理幾何約束（相機外參、李群 $SO(3)$ 旋轉、測地曲率阻尼）。
2. **四圖一表先行鎖死**：動手編碼前預先鎖死數值邊界，產出標準化 `task_spec.yaml`。
3. **異常自癒與根本診斷**：曲率發散或顯存報警時，由大腦分析日誌下發自適應分塊/阻尼自癒方案。
4. **無縫開工與記憶定錨**：秒讀 `SYSTEM_STATUS_LATEST.md`，1 秒找回最新模組戰況，杜絕認知漂移與失憶。

### 4.2 三大法定禁止紅線（絕對嚴禁交給 Gemini 大腦）
1. ❌ **嚴禁算百億浮點矩陣乘法（FLOPs）**：DiT 去噪擴散步長、SRAM 融合算子全歸第三辦公室本機 GPU，大腦不承擔此類運算。
2. ❌ **嚴禁高頻毫秒級硬體輪詢（Polling）**：顯存與硬體中斷全歸第二辦公室 `VRAMGuardDynamicScheduler` 本地攔截，嚴禁高頻輪詢大腦。
3. ❌ **嚴禁私密密鑰與未脫敏大檔外洩**：私鑰與未脫敏大檔全歸第一辦公室本地 ZDR `zero_()` 銷毀與 SHA-256 存證，大腦只審查脫敏後之體檢回執。

---

## 規章五：主神兵 CLI 統御與零記憶操作公理（Master CLI Statute）

> 🔱 **「CLI 就是 PHANTOM GRID 的神兵！」**  
> 全軍調度一律以主神兵 `phantom`（`phantom_cli.py` / `phantom.bat` / `phantom.ps1`）為唯一合法統一操作台。

### 5.1 零記憶負擔：三大調度模式公理
1. **模式一【極致偷懶 1-7 數字選單】**：
   - 終端機直接敲 `phantom`（不帶任何參數），自動彈出 1~7 數字直覺選單，按個數字鍵即刻通車！
2. **模式二【盲打極速數字直達】**：
   - `phantom 1`：查看 14 把神兵戰備現況與系統大盤（`status`）
   - `phantom 2`：Phase 0 一鍵安裝、依賴自癒與大腦咬合（`bootstrap`）
   - `phantom 3 "<指令>"`：呼叫 Gemini 頂層大腦推導任務規格（`brain`）
   - `phantom 4`：檢測第二辦公室 50GB 極限顯存熔斷守門（`guard`）
   - `phantom 5`：檢測第一辦公室 Phase 4 ZDR 物理銷毀與 SHA-256 存證（`audit`）
   - `phantom 6`：一鍵跑通全套神兵單元測試（`test`）
   - `phantom 7`：執行端到端 1 秒雲端大腦心跳檢測（`ping`）
3. **模式三【單字母超短別名】**：
   - 支援 `phantom s` (1), `phantom b` (2), `phantom ai` (3), `phantom g` (4), `phantom a` (5), `phantom t` (6), `phantom p` (7)。

---

## 規章六：雙向回流與金庫保全規章（Vault Safeguard Statute）

1. **C 槽戰鬥鏡像 ✕ G 槽主權真身金庫分工公理**：
   - C 槽（NVMe SSD）負責極速編譯、跑算力、單元測試；
   - G 槽（我的雲端硬碟）為唯一真理來源（Single Source of Truth），永生不滅。
2. **收工即回流鐵律**：
   - 凡作戰完畢、閒置或收工交接時，所有戰果產出必須全自動四軌同步固化回流至 G 槽真身金庫，嚴格死守 Zero-Desktop Pollution，維持桌面 100% 潔癖！
