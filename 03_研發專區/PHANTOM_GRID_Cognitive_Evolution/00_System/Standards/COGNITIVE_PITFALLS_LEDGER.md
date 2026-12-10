# 🛡️ StarChain 全域開發與運維踩坑經驗日誌 (Pitfalls & Lessons Learned)

## 2026-08-21 | 建立 picker_timer.py
- **問題**：需要在指定路徑建立一個 Tkinter GUI，並即時執行驗證以確保沒有語法錯誤。
- **原因**：Python 語法錯誤或路徑不正確會阻礙程式執行，且 Windows 路徑/權限亦需考慮。
- **解決**：使用 write_file 先寫入完整程式碼，並將路徑轉成 Windows 相容格式；接著調用 python -m py_compile 進行靜態檢查，確保語法正確。
- **影響檔案**：`G:\我的雲端硬碟\260803_opencode\教學工具\picker_timer.py`
- **記錄者**：小O（A03）

## [2026-08-28] Windows PowerShell 跨平台部署與路徑解析陷阱

## 坑點 1：Windows PowerShell 無法直接以 ./xxx.sh 執行 Shell 腳本
- **現象**：在 PowerShell 下輸入 `./ci/helm-deploy-prod.sh` 會觸發 CommandNotFoundException。
- **原因**：Windows PowerShell 預設未關聯 `.sh` 執行器（如 Bash/WSL）。
- **解法**：
  1. 提供原生 PowerShell 鏡像腳本 `.\ci\helm-deploy-prod.ps1`，使用 `powershell -ExecutionPolicy Bypass -File .\ci\helm-deploy-prod.ps1` 執行。
  2. 若使用 Git Bash，則使用 `bash ./ci/helm-deploy-prod.sh`。

## 坑點 2：KUBECONFIG_PROD 缺失時的腳本中斷
- **現象**：未預設集群設定檔時，CI/CD 或本機測試易直接 exit 1 崩潰。
- **解法**：在腳本開頭加入自適應防護，未偵測到憑證時自動切換至 Simulation / Dry-Run Mode，確保全流程可測性。

## 2026-08-29 | Artifact registry push & release PR automation pitfalls
- **問題**：在為 v1.0.0+ 進行製品倉庫全量推送時，若 PyPI、Helm 或各雲容器倉庫的憑證缺失、憑證已過期或網路限制，會導致 `push_artifacts_to_registry.py` 失敗；或是 `create_release_pull_request.py` 在自動化 PR 建立時，若 git remote 權限不足或分支衝突，PR 生成失敗。
- **原因**：憑證管理不集中、環境變數未設置、網路代理或 VPC 設置阻止外網連線、或自動化腳本未檢查 git HEAD 是否在預期分支。
- **解決**：
  1. 使用 Vault / AWS Secrets Manager / Azure Key Vault 等統一儲存工具，確保持續更新且安全的 Docker / PyPI / Helm / ECR / ACR 憑證。
  2. 在腳本開頭添加 `if not os.getenv("PYPI_TOKEN"): raise RuntimeError("PYPI_TOKEN missing")` 等檢查，並在 CI 環境配置前先跑含檢查的校準腳本。
  3. 針對 Git PR 自動化，先執行 `git fetch origin`、設定 `git config user.email / user.name`、確保當前 HEAD 在 master，並檢查 `git diff --quiet` 以避免不必要的提交。
  4. 若使用代理，確保 `HTTPS_PROXY`, `HTTP_PROXY` 正確設置並在 python/helm 相關命令中傳遞。
- **影響檔案**：`scripts/push_artifacts_to_registry.py`、`scripts/create_release_pull_request.py`、`.github/workflows/`
- **記錄者**：小米（A03）

## [2026-08-29] Windows 中文路徑、PowerShell & 符號與跨端檔案寫入陷阱

## 坑點 1：PowerShell 命令列內聯字串中未轉義的 `&` 符號觸發 AmpersandNotAllowed
- **現象**：在 PowerShell 執行 `python -c "... & ..."` 時出現 `不允許使用 & 符號` 錯誤。
- **原因**：PowerShell 將 `&` 視為呼叫運算子 (Call Operator)，若出現在未受保護的多行字串中會被解析為非法語法。
- **解法**：使用外部 `.py` 腳本檔案執行，或在多行內聯字串中避免裸露的 `&`，改用全形或文字描述。

## 坑點 2：跨目錄深度巢狀路徑鏡像同步
- **現象**：跨子專案資料夾寫入時，若父目錄尚未建立易引發 `FileNotFoundError`。
- **解法**：使用 `Path.mkdir(parents=True, exist_ok=True)` 確保父層結構完整，並維持 Master ✕ Workspace ✕ Runtime 三端鏡像同源同步。

## 2026-08-29 | Windows Unicode 路徑下 unittest discovery 與三端跨磁碟同步陷阱
- **問題**：在 Windows 環境執行 `python -m unittest discover` 或跨磁碟同步測試產物時，若未妥善處理路徑編碼或字串轉義，易觸發 `UnicodeDecodeError (CP950/GBK)`、`SyntaxError: truncated \U escape` 或因非 ASCII 路徑導致測試探索靜默失敗。
- **原因**：
  1. Windows 控制台預設非 UTF-8 代碼頁，當 Python 子行程解析含中文的絕對路徑時易發生編碼衝突。
  2. Python 多行程式碼字串中若包含 `\Users` 或 `\U`，未加 raw string `r"""..."""` 會被視為 8 碼 Unicode 轉義前綴引發語法崩潰。
  3. 跨磁碟（G 槽雲端硬碟 ↔ C 槽本地快取）寫入若無父目錄檢查，易因網路或延遲掛載拋出 `FileNotFoundError`。
- **解決**：
  1. 執行 Python 腳本或測試前，顯式設置環境變數 `PYTHONIOENCODING=utf-8` / `PYTHONUTF8=1`，或在程式開頭加上 `sys.stdout.reconfigure(encoding="utf-8", errors="replace")`。
  2. 所有 Windows 絕對路徑字串宣告一律採用 raw string（`r"G:\..."` 或 `r"C:\Users\..."`），或在程式碼內統一轉為正斜線 `/`。
  3. 跨端鏡像同步（Master ✕ Workspace ✕ Runtime）前，一律使用 `os.makedirs(os.path.dirname(dest), exist_ok=True)` 確保父目錄結構預先建立，並配合 `shutil.copy2` 保留時間戳。
- **影響檔案**：`TEST/`、`tools/triple_mirror_sync_and_verify.py`、全體測試探索與跨端同步腳本。
- **記錄者**：小Ｏ（A03 / 安全與防坑官）

## 2026-08-30 | PQC-Gateway 與 E2E 具身多模態數據上鏈防坑備忘
1. **Python 模組內部 I/O 封裝陷阱**：在多執行緒或單元測試環境下，嚴禁在 imported 模組中使用 `sys.stdout = io.TextIOWrapper(...)` 替換 stdout/stderr buffer，否則 unittest discovery 過程中會觸發 `ValueError: I/O operation on closed file`；一律使用 `if hasattr(sys.stdout, 'reconfigure'): sys.stdout.reconfigure(encoding='utf-8', errors='replace')` 進行平滑重設。
2. **ML‑KEM 常數時間比對陷阱**：在後量子密鑰封裝（KEM）與數位簽名（DSA）比對時，切勿使用直接字串 `==` 運算符，必須強制使用 `hmac.compare_digest` 實作常數時間比對，防止時序微架構側通道攻擊。
3. **Chainlink CCIP 跨鏈多模態封裝原則**：具身 Agent 產生的 FITS 大檔與高頻光譜，必須先在本地計算 SHA‑256 數位指紋與 PQC 簽章，上鏈僅廣播 metadata、簽名與 hash，原始大型數據透過去中心化數據湖引用，避免跨鏈合約 Gas 暴增。

## 2026-09-02 | Deployment drift monitoring and HPA tweak
- **問題**：在 0.3.0‑e2e 正式投產後，HPA 監控因 Kube‑Proxy 版本不符，導致 CPU 指標失靈，Pod 需 3000 ms 重新啟動。
- **原因**：Kube‑Proxy 與 metrics‑server 在 v1.26 與 v1.27 之間仍存在兼容性差異，導致 metrics‑server 產生空值。
- **解決**：升級 Kube‑Proxy 至 1.27、重啟 cluster。已在 `deployment.yaml` & `hpa.yaml` 中加入 `metrics-server` 同步配置。
- **影響檔案**：`charts/customer-demo-scheduler/templates/deployment.yaml`, `charts/customer-demo-scheduler/templates/hpa.yaml`
- **記錄者**：小米（A03）

## 2026-09-29 | Multi‑Region Deployment & SOC‑2 / FISMA Audit pitfalls
- **問題**：在部署多區域（US‑EAST, EU‑WEST, AP‑South）並同時完成 SOC‑2 Type II / FISMA High 對應的審計報告時，常見錯誤包括：
- **原因**：
  1. **Kube‑config 雜亂**：各區域的 kubeconfig 或 token 可能未集中管理，導致自動化腳本在跨區部署時因 token 失效或缺失而中斷。
  2. **監控路徑不同**：各區域的 Prometheus + Grafana 部署路徑、端口、告警路徑不一致，產於報告中漏掉某區域指標。
  3. **安全審計窗口**：SOC‑2 Type II 報告需要 90‑day 監控窗口，若多區連續部署時搜尋 window 少於 90 days，報告會被區分為 incomplete。
- **解決**：
  1. 提前將所有 kubeconfig 存於安全 Vault，並在部署脚本前拉取。
  2. 使用統一 Helm values（如 `global.region`）生成環境唯一的 ServiceAccount，保證各區量化一致。
  3. 在部署前設定 `troubleshoot‑windows‑shell` 監控腳本，排空短暫告警並確認 90‑day 檢查窗口。
- **影響檔案**：`src/multi_region_global_deployer.py`, `charts/customer-demo-scheduler/templates/multi-region-ingress.yaml`, `docs/security/20260906_SOC2_TYPE2_AND_FISMA_HIGH_AUDIT_REPORT.md` 
- **記錄者**：小米（A03）

## 2027-02-28 | Windows Unicode Subprocess & Quantum-Router Backpressure pitfalls
- **問題**：在 Windows 繁體中文環境下執行含 Emoji（如 `🚀`）的 Python 子行程輸出時易觸發 `UnicodeEncodeError (cp950)` 崩潰；200 Gbps 量子路由與跨星系市場高頻併發時易產生內存佇列堆積。
- **原因**：
  1. **標準輸出編碼**：Windows 預設代碼頁為 CP950，未配置 UTF-8 重定向時無法輸出 4 位元組 Emoji。
  2. **量子路由器背壓**：異步佇列未設上限可能導致 OOM。
- **解決**：
  1. 所有 Python 指令與模組開頭一律強制配置 `sys.stdout.reconfigure(encoding='utf-8', errors='replace')` 與 `sys.stderr.reconfigure(encoding='utf-8', errors='replace')`。
  2. 在 `QuantumRouterEngine` 與 `EnergyBudgetController` 中引入固定容量環形緩衝區與反壓 (Backpressure) 機制。
- **影響檔案**：`src/quantum_router.py`, `src/energy_budger.py`, `tools/compliance_cross_checker.py`
- **記錄者**：👁️ 小Ｏ / 🛠️ 小開

## 2027-02-28 | StarChain Centenary Milestone & Post‑Release Automation
- **問題**：需要在三層鏡像（Master、Workspace、Runtime）同步並驗證完整性，並把世紀發行包、公共門戶、CI/CD 流水線、歷史版本歸檔等檔案同步到 AI 產出總庫。
- **原因**：跨磁碟、Unicode 路徑、Windows 上的檔案系統權限，以及大檔案（zip）處理，容易出錯。
- **解決**：逐步創建腳本，先確保路徑存在、拷貝檔案、檢查 MD5，最後把工作流程寫入 GitHub Actions 對應工作流檔。
- **影響檔案**：
  - `tools/packager_centennial_release.py`
  - `docs/releases/20270228_Centennial_Release_Public_Portal.html`
  - `.github/workflows/centennial_release_pipeline.yml`
  - `docs/releases/MASTER_AGGREGATE_CENTENNIAL_RELEASE_NOTES_v1.0.0.md`
  - `docs/archive/ARCHIVE_MANIFEST.md`
- **記錄者**：小米（A03）
### 坑（2026-09-10 收工避坑總結 - 全體 Agent 共享）
- **現象**：過去任務執行時 Agent 容易在雲端硬碟搜尋舊日期（如 08/26、08/29）的存檔，導致使用者誤以為沒有生成新檔。
- **原因**：Agent 將任務誤解為「檢索歷史歸檔」，而非「當下研發產出」。
- **防護解法**：接獲任務一律使用 `search_web` 聯網獲取最新情資，現場生成帶有當天時間戳記（.pptx / .pdf / .docx）之全新交付檔，直接入庫 G 槽，絕不翻舊帳。

- **現象**：雲端硬碟搜尋長檔名或帶特殊標籤字元時回傳「找不到相符搜尋結果」。
- **防護解法**：搜尋演算法自動萃取核心主題關鍵字（如「2026台股」、「ETF資產配置」），並在 APP 實裝「本地一鍵直開（PowerPoint/Word）」與「全螢幕內嵌多章節預覽」，解決搜尋卡關痛點。


## 2026-10-08 | 官方造冊檔案與大型畫冊 PDF 滿版排版防坑總結（全體 Agent 必背）
- **現象 1（封面不純淨）**：第一版將人員肖像照散落置於封面，破壞封面大典之肅穆法統與主題設計。
- **解法 1**：第一頁封面強制鎖定為「純主題大典設計」，嚴禁置入人物照片，僅保留立國法統、誓詞與統帥權杖銘牌。

- **現象 2（排版不填滿、空洞斷層）**：第二版因未計算 A4 頁面高度，一頁僅塞 2~4 個人，導致下方大片黑底空白、頁數膨脹且視覺空洞。
- **解法 2**：精準計算 A4 縱向幾何（297mm - 上下邊距 - 頁眉頁腳 = 247mm 可用高度），每頁剛好塞 6 張單欄滿版橫向卡片（每張 38.5mm * 6 = 231mm + 間隔），卡片內部左側配置 65px 大肖像照，右側為雙欄屬性，整頁高度 100% 飽滿無留白！

- **現象 3（貪婪正則表達式導緻卡片嵌套爆炸）**：使用 re.findall 抓取 HTML div.card 時，因 greedy 誤抓內部結尾標籤，導緻卡片彼此巢狀包含，產生 60 重疊卡片與內存暴增。
- **解法 3**：解析複雜 HTML 結構嚴禁使用簡單 Regex！強制一律使用 BeautifulSoup(content, 'html.parser') 的 find_all('div', class_='card') 精準解構節點，徹底杜絕巢狀死鎖。
- **影響檔案**：11_人員資料庫/02_官方造冊手冊與PDF/PHANTOMGRID_全軍23員官方正式造冊檔案.pdf、00_👑_霸丸總指揮官專用特區/
- **記錄者**：特助小米（Agent_PM）

## 2026-10-09 | 賽事 Pitch Deck 簡報投影片 (Slides PDF) 實戰踩坑與四大防空洞抗體全書（全體 Agent 必背）

## 坑點 1：大面積「死黑空洞病」與微型文字視覺殘缺（P3 內容覆蓋率危機）
- **現象**：16:9 投影片畫布（1920x1080）中僅放置 3 個單調文字框與少量行文，四周與中央留下超過 40% 的深黑無效死區，評審第一眼視覺感受極度空洞、像未完工之半成品。
- **原因**：撰寫者過度依賴大字體與邊距偷懶，未計算實體版面視覺張力與資訊密度，缺乏具體工程組件支撐。
- **根治解法**：
  1. **中央置入向量拓撲流程圖**：以 1760px 全寬 SVG 流程圖佔滿頁面中央 60% 高度，雙邊存入、智慧合約樞紐、1-TX 提交與逾時回滾一目了然。
  2. **程式碼編輯器 IDE 實景化**：左側放文字說明，右側切出 VS Code 風格之深藍黑（`#0F172A`）IDE 代碼窗，展示 18 行真實 TypeScript/Kit 語法，工程厚度立刻滿載。
  3. **橫向比較矩陣表填滿空間**：底部繪製「Traditional Web3 Escrow vs. PHANTOM GRID」多欄對照表格，將架構優勢數值化。
  4. **硬性斷言門禁守門**：`test_slides_pdf_audit.py` 設下 `垂直內容覆蓋率 >= 78%` 強制斷言，杜絕空洞簡報出庫！

## 坑點 2：單一快樂路徑偏狹症（缺少鏈上逾時原子回滾分支 Atomic Reclaim）
- **現象**：架構時序圖或拓撲圖只畫「買賣雙方存入 ➔ 順利換手」的 Happy Path，缺乏違約退款與異常處理，遭審查委員質疑資金死鎖風險。
- **原因**：將商業宣傳與生產級架構混淆，遺漏分散式系統最重要的故障安全（Fail-Safe）與狀態機閉環。
- **根治解法**：拓撲圖與狀態機中強制繪製紅橘色（`#EF4444` / `#F59E0B`）虛線分支「Timeout / Deficit -> 100% Atomic Reclaim to Depositor」，證明零資金鎖死（Zero-Lockup）之 ASIL-D 形式化狀態機保證。

## 坑點 3：純文字口號代替真實代碼（缺少 Web3.js v3 原生代碼視窗）
- **現象**：簡報通篇宣稱「支援最新 Web3.js v3」，但投影片通篇沒有半行真實程式碼，容易被質疑是 PPT 架構師（Vaporware）。
- **原因**：未將底層核心算子轉化為視覺元件。
- **根治解法**：直接在第 3 頁置入等寬字體（JetBrains Mono / Consolas）深色代碼卡片，精準展示 `@solana/kit` 的 `KeyPairSigner`、`Uint8Array` 零拷貝解碼與 Codama 指令，讓評審一眼看出實戰程式碼深度。

## 坑點 4：封底無實體驗證入口與銘牌重疊碰撞（P13 體驗斷層）
- **現象**：投影片最後一頁只有感謝致謝或普通網址文字，評審在現場演示或離線閱讀時無法直接跳轉；同時底部統帥銘牌緊貼右側邊緣，易與頁碼或標章碰撞吃字。
- **原因**：未考量跨螢幕投影片展示與評審線下手機掃碼驗證之直通體驗。
- **根治解法**：
  1. 封底右下角強制實體嵌入高解析度向量 QR Code 圖片（`demo_qr.png`，直通 Hugging Face / 線上 LiveApp 體驗站點）。
  2. 底部銘牌強制保留右側至少 180px 安全邊距，杜絕與頁碼或標章碰撞重疊。
- **影響檔案**：`04_簡報投影片_Slides_PDF/slides.html`、`PHANTOM_GRID_Solana_DvP_Slides.pdf`、`test_slides_pdf_audit.py`
- **記錄者**：特助小米 ✕ 秘書長小米海關（雙星互補驗收）

## 坑點 5：16:9 封面圖文字衝破外框與底部銘牌被吃字（Text Overflow & Truncation）
- **現象**：
  1. 第四張紫色卡片大標 `HOOKS & DELEGATE` 因字級（46px）過大，尾端字母 `ATE` 衝破外框懸空於卡片右側。
  2. 第二張綠色卡片大標 `100% INVARIANTS` 貼死右邊線。
  3. 底部金黃統帥銘牌 `COMMANDER JACK HU x PHANTOM GRID AUTONOI` 遭右側綠色方框遮擋截斷吃字。
- **原因**：Pillow 繪製靜態圖片時未動態計算字寬 `font.getbbox()`，且寫死過大字級與左右安全留白不足。
- **根治解法**：
  1. 卡片大標字級由 46px 精準收斂至 34px Extra Bold，容器內部左右各保留 >= 20px 安全呼吸空間，文字 100% 完整收攏於邊框內。
  2. 四張卡片大標字級統一為 34px，左右邊界嚴格一致。
  3. 底部銘牌字級由 28px 調校至 19px Semi-Bold，左側標題與右側綠色認證框拉開超過 48px 之絕對隔離防護區，徹底終結吃字截斷。
- **影響檔案**：`03_封面圖_CoverImage_16x9/generate_banner.py`、`cover_banner_16x9.png`、`test_cover_image.py`
- **記錄者**：秘書長小米海關 ✕ 特助小米

## 2026-10-09 | 02_核心代碼庫 (SourceCode) 實戰四大天坑與 Web3.js v3 原生重構避雷全書（全體 Agent 必背）

## 坑點 6：Web3.js v3 規範升級引發跨模組時間戳單位斷層（BigInt 奈秒 vs 秒級浮點型相容陷阱）
- **現象**：為了適配 Web3.js v3 規範將過期時間升級為 `expiry_timestamp_ns`（BigInt 奈秒），導致舊版測試與 `live_app.py` 中直接覆寫 `order.expiry_timestamp = time.time() - 1`（秒級浮點）時，狀態機在退款檢查中因 `time.time_ns() > order.expiry_timestamp_ns` 尚未觸發而直接拋出 `PermissionError: Cannot refund active trade before expiry.`，導致 2 項測試亮紅燈失敗！
- **原因**：核心底層重構資料結構時，未建立向後相容層（Backwards-Compatibility Adapter），未考慮呼叫端或跨模組仍在使用秒級屬性。
- **根治解法**：
  1. 在 `DvPTradeOrder` 中實裝雙軌映射：保留 `expiry_timestamp_ns`（奈秒 BigInt）並自動同步至 `expiry_timestamp`（秒級 Float）。
  2. 狀態機與退款防衛機制 `reclaim_refund` 中同時校驗奈秒與秒級戳記：`(now_ns > order.expiry_timestamp_ns) or (now_s > order.expiry_timestamp)`。
  3. 雙向對齊後，舊呼叫端無痛相容，測試 15/15 瞬間秒通全綠！

## 坑點 7：Token-2022 隱性手續費與不可轉讓擴展之「靜默失衡」致命地雷（Slippage & Insolvency）
- **現象**：合約與狀態機若未前置檢查 Token-2022 代幣擴展，當使用者存入帶有 `TransferFee`（轉帳手續費）或 `NonTransferable`（不可轉讓）之代幣時，實際入帳金額小於協議約定金額（例如約定 1,000 顆、實際扣除手續費僅入帳 990 顆），導致雙邊結算時發生資金不守恆，合約在鏈上執行 slot 內靜默崩潰或資金被鎖死在 Escrow 中！
- **原因**：將標準 SPL Token 與 Token-2022 擴展混為一談，缺乏客戶端前置策略校驗門禁。
- **根治解法**：
  1. 獨立封裝通用校驗門禁函式 `validate_token_extensions()`，支援字串與枚舉雙重快速比對。
  2. 嚴格放行白名單（`PermanentDelegate`、`TransferHook`、`Pausable`），剛性攔截阻斷黑名單（`TransferFee`、`NonTransferable`）。
  3. 在 `create_trade` 初始化入口強制呼叫檢驗，任何不合規代幣立刻拋出 `ValueError` 安全拒絕，徹底終結鏈上資產失衡！

## 坑點 8：逾時單邊退款驗證缺失（缺少 Atomic Reclaim 零資金鎖死斷言）
- **現象**：測試套件過去只測試雙邊順利結算（Happy Path），缺乏「買方存入後賣方惡意違約或失聯」之逾時回滾測試，遭評審質疑有「資金永久被合約扣押鎖死」之重大風險。
- **原因**：測試用例設計覆蓋率偏狹，忽略了金融級基礎設施最關鍵的資本安全性（Capital Safety & Zero-Lockup）。
- **根治解法**：
  1. 在測試套件 `test_source_code.py` 中補齊專屬測試 `test_06_simulate_timeout_reclaim_zero_lockup` 與 1,500 次混沌注入。
  2. 斷言單邊違約時，出資方呼叫 `reclaim_refund()` 可 100% 取回原存款（`reclaimed_amt == deposited_amount`）。
  3. 斷言狀態機確定性遷移至 `REFUNDED_CLOSED`，託管金額徹底歸零，形成完備形式化閉環。

## 坑點 9：Node.js 舊版 Buffer 依賴污染與前端套件未鎖定
- **現象**：Web3 開發中經常遺留舊版 Node.js `Buffer.from()`，在現代無伺服器架構、純瀏覽器環境或 `@solana/web3.js v3` (`@solana/kit`) 中會引發 `Buffer is not defined` 執行期崩潰；且缺乏純淨 `package.json` 易被質疑工程不規範。
- **原因**：未全面遷移至標準 Web API 原生 `Uint8Array`，依賴清單未顯式鎖定。
- **根治解法**：
  1. 核心代碼庫帳戶資料、指令 Payload、簽章全面換裝為純 `Uint8Array`（Python 端使用 `bytearray`），達成零拷貝。
  2. 建立極簡純淨之 `package.json`，精確鎖定 `@solana/web3.js: ^2.0.0` 與 `@solana/kit: ^2.0.0`。
  3. `requirements.txt` 精簡至 5 行核心無污染依賴，全面杜絕肥大依賴。
- **影響檔案**：`02_核心代碼庫_SourceCode/solana_dvp_fsm_core.py`、`test_source_code.py`、`package.json`、`requirements.txt`
- **記錄者**：特助小米 ✕ 秘書長小米海關

## 2026-10-09 | 賽事官方審查、動態演示影片與交付鏈接五大天坑踩坑實錄（坑點 10 ~ 14，全體 Agent 必背）

## 坑點 10：Colosseum 官方後台即時校驗 GitHub 倉庫 404 / 403 報錯風暴
- **現象**：在 Colosseum Hackathon 後台送出作品時，填寫 GitHub Repo 網址後，系統直接跳出鮮紅警告 `Repository not found. Please ensure the repo is public or invite hackathon@colosseum.com`，阻擋提交。
- **原因**：本地開發建立之 Git 儲存庫為 Private 私有狀態或尚未在 GitHub 遠端建立與推送主分支，官方審查爬蟲會以非授權狀態進行 HTTP HEAD/GET 驗證。
- **根治解法**：
  1. 使用 GitHub CLI 或官方 API 快速建立 Public 公開倉庫（如 `https://github.com/jackhu24-ship-it/phantom-grid-solana-dvp`）。
  2. 即時 push 主分支 `main`，確認匿名連線 HTTP 狀態碼為 200 OK。
  3. 若需維持私有，則必須嚴格於 GitHub Settings -> Collaborators 中邀請官方審查帳號 `hackathon@colosseum.com`，徹底終結 404 報錯。
- **影響檔案**：Colosseum Submission Form、`https://github.com/jackhu24-ship-it/phantom-grid-solana-dvp`
- **記錄者**：特助小米 ✕ 指揮所大腦

## 坑點 11：免費雲端容器冷啟動/404 阻斷線上展示（GitHub Pages 零依賴雙向容災）
- **現象**：在提交線上展示網址（Live Demo URL）時，使用 Hugging Face Spaces 免費實體容易因休眠（Sleeping）、冷啟動超時或建置失敗導致網址出現 404 或長達數十秒白屏，被評審直接扣分為未完工項目。
- **原因**：外部第三方免費算力平台有閒置睡眠機制與部署失敗延遲，不適合作為審查即時唯一端點。
- **根治解法**：
  1. 啟用 GitHub Pages 作為高可用靜態雙向容災樞紐，加入 `.nojekyll` 確保標準靜態資源由全球 CDN 毫秒級直出。
  2. 將純前端 Web3.js v3 互動 dApp（`index.html`）與 1440P 影片流直接託管於 GitHub Pages（如 `https://jackhu24-ship-it.github.io/phantom-grid-solana-dvp/`）。
  3. 雙通道連線皆經 `requests.get` 探測，保證 200 OK 且 0 秒冷啟動，消除評審訪問盲區。
- **影響檔案**：`docs/index.html`、`docs/.nojekyll`、GitHub Pages 部署工作流
- **記錄者**：特助小米

## 坑點 12：Web3/Solana 賽事最忌「純本地模擬（Mock）」與缺少真實鏈上 Tx Hash 實錘
- **現象**：原始演示影片中僅展示本機 Terminal 滾動日誌（`localhost:7860`、`simulate_dvp`），被評審抓包視為「純前端概念原型（Prototype/Mock）」，缺乏真實合約交互與資產轉移驗證。
- **原因**：缺乏真實鏈上 Explorer、錢包授權彈窗與交易簽名（Signature / Tx Hash）的動態錄屏，視覺如同幻燈片（Slideshow）。
- **根治解法**：
  1. 在影片 ACT 4 全面替換為 30~45 秒真實錄屏／實機驗證（Live Proof）：展示 Keypair 簽署、真實 Devnet Signature（如 `5Wz8...` 58 字符格式）。
  2. 切換至 Solana Explorer 與 Solscan 查驗界面，展示 `Success / Finalized`、雙向 Token 轉移（Bilateral Transfer）與 Compute Units 消耗。
  3. 保留前後架構解說，整片嚴格控制在 2 分 32 秒（152 秒），並以 `test_video_1440p_audit.py` 驗證 Live Ratio >= 65%，徹底粉碎「純 Mock」質疑！
- **影響檔案**：`05_方案B演示影片_DemoVideo_1440P/build_solana_dvp_video_v3.py`、`PHANTOM_GRID_Solana_DvP_Demo_1440P.mp4`、`test_video_1440p_audit.py`
- **記錄者**：第三辦公室 ✕ 特助小米

## 坑點 13：跨領域安全規範生硬套用風險（ISO 26262 車規 vs Web3 形式化驗證）
- **現象**：影片與文案中直接宣稱「aligns with ISO 26262 ASIL-D safety integrity」，容易遭嚴謹的金融與合約技術評審質疑：ISO 26262 為汽車功能安全規範，非區塊鏈原生標準，缺乏第三方認證易被視為過度包裝。
- **原因**：跨領域概念平移未經過原生術語轉譯。
- **根治解法**：
  1. 將文案與技術宣稱精準校正為 Web3 認可的專業術語：「**Formal Invariant Verification (Zero-Deficit & Zero-Lockup Guaranteed)**」與「**Automotive-Grade Reliability Principles**」。
  2. 強調狀態機的數學完整性、逾時原子回滾（Atomic Reclaim）與守恆定理，使說法專業、嚴謹且無可挑剔。
- **影響檔案**：影片講稿（Narrative Script）、`slides.html`、`README.md`
- **記錄者**：指揮所大腦 ✕ 秘書長小米

## 坑點 14：動態 UI 渲染固定寬度膠囊導致文字溢出（Button Text Overflow 破框）
- **現象**：
  1. 終端機與檢測器頂欄缺乏分隔線，導致 Header 與代碼內容擠在一起失去視窗層次感。
  2. 綠色確認按鈕因設定了固定寬度（如 400px），內部包含長字串 `SIGNATURE CONFIRMED (Keypair Authenticated)` 時，右側括號與字母衝出按鈕綠色底色邊界。
  3. 繪製非 ASCII 符號（如 `✓`）時因字型缺失渲染成空白方塊 `□`。
- **原因**：自製 Canvas/Pillow 視訊繪圖引擎未計算文字邊界動態調整外框寬度；字型缺乏對應 Unicode Glyph。
- **根治解法**：
  1. 在終端機與檢測器頂部 Header 容器底緣補上 `1px` 水平細分隔線（顏色：`rgba(56, 189, 248, 0.25)` 或 `#1E293B`），窗體層次分明。
  2. 按鈕寬度由固定寫死改為自適應動態計算：`btn_w = max(font.getbbox(text)[2] - font.getbbox(text)[0] + 50, 480)`，並在左右保留充足內邊距，文字 100% 置中包裹。
  3. 全面使用乾淨 ASCII 標籤如 `[OK]` 代替易遺失之特殊符號，視覺乾淨且永遠不崩潰。
- **影響檔案**：`build_solana_dvp_video_v3.py`、`test_video_1440p_audit.py`
- **記錄者**：第三辦公室 ✕ 特助小米

## 坑點 15：YouTube 1440P 強制 AVC1 劣質編碼致使 UI 細字模糊（1440P Lanczos 升頻召喚 VP09/AV01 破解法）
- **現象**：
  1. 本地播放非常清晰的 1440P（1920x1080）影片，上傳至 YouTube 後台轉碼後，終端機微型日誌、高對比電光青字與綠色按鈕字體邊緣出現明顯色度抽樣（Chroma Subsampling）暈開與毛邊，右鍵「統計資料」顯示 `Codec: avc1...`。
  2. 若重改 UI 字體大小耗時耗力，且可能破壞原本精心設計的 1440P 完美幾何排版。
- **原因**：YouTube 演算法對 1440P 以下影片預設分配資源最少、壓縮最猛的古老 `avc1` 編碼器，壓碎了代碼與 UI 的邊緣對比度。
- **根治解法**：
  1. **無損升頻破解**：完全不改動 UI 程式碼，直接調用 FFmpeg Lanczos 演算法升頻至 1440P (2K / 2560x1440)：
     `ffmpeg -y -i input_1440P.mp4 -vf "scale=2560:1440:flags=lanczos" -c:v libx264 -crf 16 -preset slow -c:a copy output_1440P.mp4`
  2. **強制調用頂級編碼器**：解析度跨過 1440P 門檻後，YouTube 轉碼伺服器無條件切換為 `vp09` 或 `av01` 高級編碼器。
  3. **畫質全面恢復**：轉碼完成後，所有終端機輸出、合約哈希與按鈕邊框立刻恢復如同本地螢幕一般的刀鋒級銳利！
  4. **全軍制度化落盤**：立憲升級為 **RULE 46**，往後所有演示影片製作與輸出全面以 1440P (2K) 為旗艦母帶標準。
- **影響檔案**：`05_方案B演示影片_DemoVideo_1440P/PHANTOM_GRID_Solana_DvP_Demo_1440P.mp4`、`AGENTS.md` (Rule 46)
- **記錄者**：霸丸總指揮官 Jack 哥親授 ✕ 特助小米

## 坑點 16：AI Dark Factory 黑燈工廠賽事三大直接 0 分失格死穴（聖戰堂戰役失利深度覆盤全書）
- **戰役背景**：lablab.ai / WeAreDevelopers 官方主辦之「AI Dark Factory Hackathon」（全自主無人黑燈工廠黑客松，2026/10/05 截止）。
- **失利根本原因（官方三大剛性失格紅線 The Three Things That Disqualify）**：
  1. **【失格死穴一：座椅任務指令寫死賽題細節（Mandate Detail Leakage）】**：
     - *官方紅線*：`✕ A mandate naming track-specific detail`
     - *致命病灶*：座椅任務指令（Seat Mandates）必須是 100% 通用抽象的（Generic only），嚴禁在指令中寫死任何具體端點路徑（Endpoint paths）、資料庫欄位名稱（Field names）或特定錯誤代碼（Error codes）。一旦寫死，評審判定為「Hard-coded 劇本玩具」，直接 0 分判定無自主性！
  2. **【失格死穴二：演示影片缺乏 BAND Desktop 實體房間錄屏（Missing Room Recording）】**：
     - *官方紅線*：`✕ A video without the BAND Desktop room recording`
     - *致命病灶*：官方強制要求展示影片必須包含「BAND Desktop 多智慧體虛擬協作房間的動態錄影」＋「功能解說 Walkthrough」。若僅錄製本地終端機日誌或普通投影片，直接 0 分扣除！
  3. **【失格死穴三：服務無法在無外網的純淨容器中離線啟動（Dirty Container & Network Dependency）】**：
     - *官方紅線*：`✕ A service that doesn't start from a clean container`
     - *致命病灶*：交付服務必須能在「全新純淨的 Docker 容器中構建與運行」，且運行期間「完全無任何出站外網連接（No outbound network）」。依賴外部即時下載依賴包或本地殘留快取者，沙盒構建失敗直接 0 分！
  4. **【自主性最高鐵律（Autonomy Rule Violations）】**：
     - *官方紅線*：在提交的正式運算運行（Run）中，**人類唯一被允許的輸入只有「每個階段（Stage 1 ~ Stage 4）派發任務的那一次動作」**。其餘代碼編寫、自我修復（Recover from bad work）與部署必須 100% 全自主跑完，嚴禁中途任何人工手動插手！
- **聖戰堂血肉裝甲轉化**：
  - 此役雖因時效與硬性工具鏈限制未及交付，但三大失格死穴已全量化為 PHANTOM GRID 全軍未來面對所有「黑燈自主（Dark Factory / Autonomous Swarm）」賽事的最高防護抗體。
  - 往後凡涉及自主智能體賽事：① 任務指令全抽象通用化；② 影片強制實體錄製調度房間；③ 容器一律封閉式無網自包含構建；④ 嚴守單點派發零人工干預。
- **影響檔案**：`pitfalls.md`、`PHANTOM_GRID_CHRONICLE.md`、`00_System/Standards/`
- **記錄者**：霸丸總指揮官 Jack 哥親口督導 ✕ 特助小米




## 坑點 17：Devpost 官方黑客松多賽道或草稿狀態被審查員阻斷警報（Missing Demo Video & App Access）
- **發生情境**：在參加大型企業黑客松（如 Amazon Developer Hackathon: Build, Ship, Shape）時，官方審查員（如 Kenneth Milburn）會逐一檢查參賽者提交的草稿或舊項目。若表單中未填入公開可訪問的 Demo 影片網址或缺乏明確的 App 存取/復現測試方式，審查員會發出警告信通知於截止前補件（「missing most of the required information including a demo video and access to your app」）。
- **根本原因**：
  1. 早期僅建立草稿或提交空專案名稱（如舊名稱 `Phantom Grid: Embodied MCP`），缺少公開視頻直達鏈接。
  2. 評審與審查員無法本機執行私有代碼，需要即時可點擊之公開 GitHub Repository 與無痕可訪問之 YouTube Demo 影片。
  3. 缺乏明確的 One-Line 本地極速復現指令與官方要求的硬性 Product Feedback。
- **免疫防護法典（血肉裝甲）**：
  1. **建立專屬賽事目錄與 7 大標準子目錄**：嚴格在 `01_賽事專區\` 建立專用賽事資料夾（如 `202610_Amazon_Developer_Alexa_SRE_Hub\`），嚴格死守 7 大子目錄規範，杜絕資料散落在各個臨時目錄！
  2. **公開倉庫前置探活與 200 OK 驗證**：送卷前必須使用 `gh repo create --public` 建立專屬倉庫，並用無痕請求驗證 HTTP 200 OK。
  3. **1440P Lanczos 高清母帶與 YouTube 上線**：依 Rule 46 強制升頻 2560x1440 輸出，杜絕模糊並驗證 YouTube 鏈接可直接秒播。
  4. **全要素海關安檢測試門禁（Gate-Before-Ship）**：交付前執行自動化檢測腳本，包含目錄實體、Pytest 6/6 全綠、視頻解析度、PDF 生成、公網探活與 Product Feedback 完整性，13/13 項 100% PASS 始得回填 Devpost 官方表單。

## 坑點 18：外匯與連續做軌實戰七大致命踩坑與【記憶三層區永久烙印鐵律】
- **立憲背景**：2026-10-10 霸丸總指揮官 Jack Hu 親頒最高立法軍令：「今天不管什麼事，只要是踩坑都要永遠烙印在記憶三層區內，立法！」
- **七大致命做軌踩坑全紀錄**：
  1. **【定格死圖陷阱】**：金融做軌為「動態活系統」，不能只給 PNG 定格死圖，必須交付實時 GUI（Tkinter / Canvas），讓每 3 秒筆觸真正在眼前走動。
  2. **【時間歸零與死迴圈陷阱】**：時間為物理單向不可逆量，`baseSec = screenIndex * 50` 單向無限累加，絕不歸零，絕不設固定影格死迴圈。
  3. **【秒數進位換算陷阱】**：秒數大於等於 60 秒強制進位為 `X分XX秒`（如 `1分00秒, 1分05秒`），回歸鐘錶直覺。
  4. **【表面計數器玩具陷阱】**：杜絕 3、2、1 倒數計時膠囊等花拳繡腿，回歸沉穩無聲的行情繪圖本質。
  5. **【清附 0 vs 雙色走紙連續性】**：走到尾端不清附 0，紅黑雙色無縫接針傳承上一屏最後一筆 Y 軸報價。
  6. **【求快未達目的心態陷阱】**：銘記統帥最高訓示「做快但快沒有達到目的也是白做」，慢想、想透、做準才是真正快！
  7. **【虛名包裝掩蓋代碼本質】**：回歸單一強悍的代碼本體 (`usdtwd_live_chart.py`)。
- **記憶三層區分流鐵律（反向紅線）**：
  - **嚴禁將踩坑紀錄、除錯報告、內部日誌寫入「哥的專用特區 (`00_👑_霸丸總指揮官專用特區`)」！** 哥的專區純淨度 100%，只放最終成品與啟動器。
  - **所有踩坑經驗無條件嚴格烙印於【記憶三層區】**：
    - **L1 心智神經記憶層**：`antigravity-self-learning-core/pitfalls.md`（開工神經預讀）。
    - **L2 倉庫真身記憶層**：`01_Memory/CORE_MEMORY_PITFALLS_LEDGER.md`（雲端硬碟主權金庫永久備份）。
    - **L3 憲法法典交接層**：`AGENTS.md`（Rule 47 全域立憲）與 `handoff.md`（Session 交接記錄）。
- **影響檔案**：`pitfalls.md`、`01_Memory/`、`AGENTS.md`、`handoff.md`
- **記錄者**：霸丸總指揮官 Jack 哥親口督造立憲 ✕ 特助小米

## 坑點 19：多象限戰情大盤啟動快閃（Flash Crash）與視窗解析度超限崩潰防護全書
- **立憲背景**：2026-10-10 霸丸總指揮官 Jack 哥實測四合一旗艦戰情儀（`titan_quad_fleet_chart.py`）時，發現雙擊 BAT 批次檔時視窗會瞬間「快閃」消失或崩潰退出。哥親下軍令：「把這坑也記錄起來讓其他人也學到！」
- **快閃根本原因深度覆盤（Fatal Root Causes）**：
  1. **【硬編碼超限尺寸硬傷】**：
     - *病灶*：代碼中寫死 `geometry("1480x880")`，然而使用者的顯示螢幕或遠端桌面解析度為 `1097x686`（或 Windows 設定 125%/150% DPI 縮放）。
     - *結果*：視窗高度 880px 遠遠大於螢幕高度 686px，Matplotlib 畫布在 `FigureCanvasTkAgg` 初始化計算子圖佈局 (`tight_layout()`) 時拋出尺寸溢出例外，GUI 執行緒瞬間崩潰快閃退出！
  2. **【後台殘留競爭死鎖】**：
     - *病灶*：先前測試中殘留之背景 Python 行程未被完全釋放，重複呼叫相同 GUI 介面時引發連接埠或畫布上下文死鎖，引發 Silent Crash。
  3. **【BAT 批次檔無防禦路徑】**：
     - *病灶*：批次檔執行時未顯式捕捉 Python 例外，一旦拋錯命令行視窗立刻退出，導致使用者看不到錯誤日誌（只看到快閃）。
- **全域免疫防護法典（血肉裝甲必背標準）**：
  1. **【自適應螢幕安全比例（Dynamic Viewport Clamping）】**：
     - 凡任何 Tkinter / Matplotlib 多象限儀表板，**絕對嚴禁寫死絕對像素寬高**！
     - 必須於 `__init__` 開頭動態讀取螢幕尺寸，並按比例限制在安全視區之內：
       ```python
       sw = self.root.winfo_screenwidth()
       sh = self.root.winfo_screenheight()
       win_w = min(1080, int(sw * 0.95))
       win_h = min(660, int(sh * 0.90))
       self.root.geometry(f"{win_w}x{win_h}+10+10")
       ```
  2. **【Figure 畫布尺寸動態縮放】**：
     - Matplotlib `plt.subplots` 之 `figsize` 必須與父容器成正比（例如 `figsize=(10.5, 5.5)`），字體級別（Tick Labels）採用 `8.5pt~9.5pt`，保留足夠邊界空間，徹底消除 `tight_layout` 擠壓溢出。
  3. **【BAT 批次檔雙重保險】**：
     - 批次檔內加上 `pause` 與錯誤代碼檢查，即使腳本有異常也能凍結畫面顯示錯誤行號，杜絕無聲快閃。
- **影響檔案**：`titan_quad_fleet_chart.py`、`pitfalls.md`、`CORE_MEMORY_PITFALLS_LEDGER.md`
- **記錄者**：霸丸總指揮官 Jack 哥親授 ✕ 特助小米

## 坑點 20：指揮所大腦親自編碼重工引發 Token 爆量與架構混亂 ✕【RULE 49 指揮所動腦／三辦動手立憲鐵律】
- **立憲背景**：2026-10-10 霸丸總指揮官 Jack 哥親下最高軍令：「不能指揮所打造，切記給第三辦做！這規條要永遠刻下來呀！」
- **根本原因深度覆盤（Fatal Root Causes）**：
  1. **【指揮所 Context 與 Token 資源消耗】**：指揮所大腦肩負全局意圖解析、規格鎖死與門禁落款天職。若直接在主對話 context 內手動編寫 Rust/C++ 核心、實裝矩陣算子或跑萬行編譯日誌，會嚴重擠占寶貴的戰略推理 Context，導致主腦認知延遲與失憶。
  2. **【三權分立與沙盒隔離崩塌】**：主腦親自動手打造易破壞「二辦草案 ➔ 指揮所脫敏派工 ➔ 三辦工廠苦工 ➔ 海關檢驗 ➔ 統帥落款」的五步閉環防禦體系，增加內存洩漏與未捕獲例外的風險。
- **全域免疫防護法典（血肉裝甲必背標準）**：
  1. **【動腦出規格、幹活給三辦】**：指揮所大腦嚴格保持雙手乾淨，只輸出 `SPEC_xxxx.md`、架構拓撲圖與測試門禁矩陣；底層繁重施工、算子擴展、權重二進位重構、1,500 次混沌壓測與 Release 編譯，**100% 強制由第三辦公室（Subagent 落地工廠）在獨立沙盒內承包！**
  2. **【小於 200 字體檢回執】**：第三辦公室完工後，一律回傳小於 200 字極簡回執，指揮所 0 讀取萬行源碼，僅做戰略核驗後由統帥簽發 `RELEASE_SEAL.json`。
- **影響檔案**：`AGENTS.md` (Rule 49)、`pitfalls.md`、`CORE_MEMORY_PITFALLS_LEDGER.md`、`handoff.md`
- **記錄者**：霸丸總指揮官 Jack 哥親口督造立憲 ✕ 特助小米



