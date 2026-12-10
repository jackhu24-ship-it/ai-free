# 🏛️ PHANToM Grid :: 第二層業務情境專項法典 (OPERATIONAL_LAWS_L2.md)
> **全軍法典版本**：`v2.0.0` (金字塔三層架構之 L2 業務情境法典，由最高統帥 Jack Hu 親裁立憲)  
> **上級總綱指針**：`AGENTS.md` (L1 核心憲法與情境路由)  
> **下級資產指針**：`GLOBAL_ELEMENTS_REGISTRY.md` (L3 全域大總表) ＆ `CORE_PITFALLS_LEDGER.md` (L3 避坑裝甲庫)  
> **適用場景**：當 Agent 接獲特定業務情境任務時，依據 L1 路由指針調閱本法典各專項章節執行。

---

## 📜 第一章：賽事文件與影片「三位一體」全域交付標準 (Rule 65)

所有參與國際黑客松、開發者競賽之白皮書、投影片、演示影片與交付文案，強制遵循三大支柱編排：

### 1. 📜 第一支柱【文書天卷標準 (`MOD-SCROLL-01`)】
- **版面覆蓋率**：垂直內容覆蓋率 $\ge 78.0\%$（調用 `flex_space_balancer` 消滅死黑空洞）。
- **字級貪婪試探**：自頂向下由 `42pt` 往 `28pt` 遞減試探，卡片大標 $\le 36\text{px}$。
- **排版微觀整形**：HarfBuzz OpenType 微觀整形（`tnum` 等寬數字 / `zero` 斜線零 / JIS X 4051 標點禁則 / 清單負縮排 `-1.8em`）。
- **統帥銘牌規範**：銘牌寬度 $\le 68\%$，且四周保留 $\ge 48\text{px}$ 安全隔離帶；Anti-Mojibake 0% 亂碼防禦。
- **四圖一表雙軌三位一體**：母本 `.md` 內嵌樹狀圖 + Mermaid 圖紙 + 資源防禦矩陣 `.csv` + 高精向量 QR Code。

### 2. 🎬 第二支柱【好萊塢視效標準 (`MOD-CINEMA-SUPREME`)】
- **解析度與影格率**：1440P 2K QHD ($2560\times 1440$, 16:9) 或 4K CinemaScope ($3840\times 1600$, 2.39:1) @ 60 FPS。
- **色彩與運鏡**：ACES 2.0 ✕ HDR10 色彩空間；好采鳥導演 (`GoodHarvestDirector`) 180° 越軸防護與 $1.35\times$ 剛性幾何阻尼。
- **句子級鎖相音畫零延遲同步 (Rule 59)**：逐句 WAV `ffprobe` 實測時長 + `0.250s` 播報氣口 + 首音節 `0.00ms` 同格點亮。
- **音訊交叉混音**：分段音訊 50ms 邊界淡入淡出、80ms 跨幕平滑交疊，全程鋪設 `-28dB` 科技環境底噪墊音，杜絕 0 分貝死寂與突發爆音。
- **版面安全帶**：底部 $110\text{px} \sim 135\text{px}$ Title Safe Area 廣播級避雷安全帶；動態向量箭頭「講到哪指到哪」。

### 3. ⚖️ 第三支柱【官方賽事要求標準 (`match_manifest.yaml` ✕ `gate-before-ship`)】
- **抽屜清點**：依據 `match_manifest.yaml` 逐項清點 10 大標準工程抽屜（`01_Specs` 至 `10_Releases`）。
- **英文送審標題**：對外交付 8 大要素強制 100% 國際純英文，標題統一採用 `PHANToM GRID :: ` 前綴。
- **影片時長門禁**：嚴鎖官方 2:00 ~ 3:00（黃金區間 `2:15 ~ 2:45`），實機 Live Demo 佔比 $> 50\%$。
- **交件探活三道門**：送件前完成 GitHub `Public` 探活 (Rule 62)、Live App `Running` 探活與禁回 `no-reply` 防護 (Rule 63)，經指揮官小米與最高統帥雙簽蓋印 (`RELEASE_SEAL`) 放行。

### 4. 🛡️ 第四支柱【四大必守鋼印動作與全量自動化測試門禁 (Four Mandatory Actions & Test Gates)】
> **最高統帥 Jack Hu 霸丸哥親裁立法**：為徹底杜絕重複發生格式缺失，全域賽事強制執行四大不可違背動作，並 100% 寫入各抽屜單元測試與海關放行門禁：
1. **封面滿版 PNG 門禁 (`03_CoverImage_16x9/cover_16x9.png`)**：
   - 必須實體存在且檔案大小 $> 10\text{KB}$。
   - 解析度強制為 16:9 比例（`1920x1080` 或 `2560x1440`）。
   - **必須 100% 滿版 (Full Bleed)**：背景漸層或圖像完整覆蓋四角，嚴禁任何白邊、黑條裁切或捲軸空洞；統帥銘牌寬度 $\le 68\%$ 且留 $\ge 48\text{px}$ 隔離帶。
2. **簡報 PDF 滿 10 頁門禁 (`04_Slides_PDF/slides.pdf`)**：
   - 必須實體存在且檔案大小 $> 10\text{KB}$。
   - **PDF 實體頁數必須精確滿足 10 頁**（`pypdf.PdfReader` 檢驗 `len(pages) == 10`，少一頁多一頁均判定違規熔斷）。
   - 對應之 `slides.html` 必須包含 10 個 `<div class="slide">` 區塊，垂直內容覆蓋率 $\ge 78.0\%$，消滅死黑空洞。
3. **1440P 示範影片 MP4 門禁 (`05_DemoVideo_1440P/demo_video_1440p.mp4`)**：
   - 必須實體存在且檔案大小 $> 500\text{KB}$。
   - 視訊規格必須為 1440P / 1080P，時長符合官方 2:00 ~ 3:00（黃金 `2:15 ~ 2:45`），實機 Live Demo 佔比 $> 50\%$。
   - 強制遵循 Rule 59 逐句鎖相 0.00ms 同步與 -28dB 科技環境底噪。
4. **全域檔案內容 100% 純英文無中文字天條 (Zero Chinese Invariant)**：
   - 賽事專案內之所有對外公開交付檔案（包含 `README.md`, `match_manifest.yaml`, `01_Specs/*`, `05_DemoVideo_1440P/*`, `07_SubmissionPackage/*`, `09_ChaosReports/*` 及所有程式碼與圖紙），**全面嚴禁出現任何中文字元（Regex `[\u4e00-\u9fff]` 檢出數必須嚴格為 0）**！
5. **全量自動化測試項目互鎖**：
   - 以上四項必須全數列入各抽屜專屬單元測試（`test_cover_image.py`, `test_slides_pdf_audit.py`, `test_video_1440p_audit.py`, `test_submission_package.py`）及海關總署合規檢驗腳本（`test_tournament_compliance_gate.py`），全綠通過方准交卷！

---

## 🖐️ 第二章：萬能操控之手 L1~L4 外部軟體實體操控特權 (Rule 6)

全軍現役 39 員將士（除名服勞役者除外）全員原生標配「萬能操控之手 (`PG-MOD-OMNI-HAND-01`)」，獲特權驅動世間任意外部專業軟體：

1. **L1 通道 (Native API / Socket / COM)**：直通 Maya, 3ds Max, Blender, AutoCAD, Office 內部 API。
2. **L2 通道 (FastMCP Protocol)**：透過標準 FastMCP JSON-RPC 網關調度支援 MCP 之外部微服務工具鏈。
3. **L3 通道 (Headless CLI / Subprocess)**：無頭命令行管道（FFmpeg, Docker, Git, Pandoc, Typst, Python 引擎）。
4. **L4 通道 (Vision Coordinate GUI)**：針對封閉無 API 之傳統軟體，啟用視覺座標識別、防破框阻尼點擊與安全沙盒點選。
- **安全天條**：全通道強制掛載 50GB 顯存硬熔斷與任務結束 ZDR 物理置零 (0.00MB) 保障。

---

## 🧠 第三章：24/7 全天候自學演化模組與五大功能配發機制 (Rule 5)

1. **五大核心功能（Room 1~5）**：
   - **Room 1**：測試期 rStar 雙軌 MCTS 樹搜索與即時思維鏈剪枝。
   - **Room 2**：JEPA 潛在因果世界模型動態推演（非生成式能量最小化）。
   - **Room 3**：DeepSeek-R1 純規則硬門禁（Rule-Based 防作弊、防死鎖）。
   - **Room 4**：Voyager 代碼技能自生庫（自動從成功經驗提煉重構工具代碼）。
   - **Room 5**：仿生睡眠記憶鞏固（離線閒置期軌跡回放、雜訊修剪、DPO 負樣本免疫）。
2. **指揮官配發全權特權**：指揮官小米獲統帥授權，可依作戰任務需要，直接將五大核心功能任意組合或全套直接安裝配發給全軍任何將士。
3. **在線/離線雙相循環**：任務期即時推演介入（Wake Phase），閒置期自動無縫切入仿生睡眠鞏固（Sleep Phase）。

---

## 🎨 第四章：3D 展廳與影音排版視窗切分標準 (SOP 1 ✕ SOP 2)

1. **SOP 1【互動驗收與一次性改檔天條】**：缺點逐項討論 ➔ 逐項對焦到定板 ➔ 進入下一題 ➔ 全數討論完畢 ➔ 一次性統整修改正式代碼，嚴禁邊討論邊污染正式檔案。
2. **SOP 2【影片視窗三部切分對焦法】**：
   - **【上部（0 ~ 100px）】**：狀態徽章、眉頭導引、核心主標題、掃描進度線。
   - **【中部（100 ~ 860px）】**：雙卡架構對比、實機 TUI 終端日誌、語音動態呼吸跳動高亮。
   - **【下部（860 ~ 1080px）】**：發言人動態黃金銘牌、即時字幕長條、廣播級 105px 避雷安全帶。


---

## 🛠️ 第五章：一鍵安裝 AGENTS 與環境收工 UPDATE 執行規範 (Rule 74)

依最高統帥聖諭立憲：**「一鍵安裝 AGENTS 在每次收工時，必須強制檢查是否需要執行 UPDATE，並將所有待辦事項確實做好無損交接！」**

### 1. 收工環境巡檢檢驗清單 (Work-End Update Checklist)
每次作戰階段告一段落、或統帥準備收工休整時，指揮所必須逐一清點以下三大 UPDATE 要素：
- **要素 1：Agent 編隊與技能環境同步**：
  檢查當日是否有新晉特化 Agent（如賽事特化神將）、新共接之 Level 4 CLI 模組（如 `director`, `packaging`）或新掛載之技能；若有，必須同步更新至一鍵安裝配置與啟動腳本。
- **要素 2：版本與大總表對齊**：
  檢查 `ROSTER.md`（39員名冊）、`MASTER_TOURNAMENT_LEDGER.md`（賽事大總表）與 `DEVELOPER_PLATFORM_IDENTITIES.md`（帳號金庫）是否已完成版本號遞增與 Git 永久刻石。
- **要素 3：沙盒潔淨與 ZDR 零殘留**：
  確認所有本機暫存檔已清空，顯存熔斷防護歸位，記憶體殘留 0.00MB。

### 2. 待辦事項無損交接天條 (Handoff Invariant)
- **唯一真理源定錨**：所有交接與待辦事項唯一登記於母本 `handoff.md`，嚴禁分散在口頭或臨時檔案中。
- **交接三要素標準**：
  1. **當前完成進度 (Completed Status)**：精確列出當前階段達成之具體成果與 Git Commit Hash。
  2. **下一階段首要任務 (Next Immediate Goal)**：明確指出下次開機時第一優先執行的核心目標。
  3. **阻礙與待決策點 (Blockers & Inquiries)**：如有需要統帥親自定奪之頂層架構決策，清楚條列，以利統帥開機時一目了然！
