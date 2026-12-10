# 🏆 PHANToM Grid :: 賽事文件與影片編排「文書天卷 ✕ 好萊塢 ✕ 官方要求」三位一體全域標準手冊 (STD-TOURNAMENT-TRI / Rule 65)

> **最高立憲聖諭（最高統帥 Jack Hu 霸丸哥 2026-10-23 親裁全域立法）**：  
> 「之後的賽事的文件、影片編排方式，全部依照【文書天卷】、【好萊塢】和【官方要求】為標準，並設定為全域設定！」  
> **主責督造**：🧠 指揮所大腦 (統帥 Jack Hu ✕ 正任指揮官小米) ➔ 🏛️ 第二辦公室 (參謀小深) ➔ 🐴 第三辦公室 (總裝指揮官小馬 ✕ 先鋒官小開)  
> **海關執法**：👩‍💼 指揮官兼海關總署長 小米 (`Gate-Before-Ship` 雙簽硬門禁)  
> **法定落款**：`[ RATIFIED & CO-SIGNED BY: 🎖️ SUPREME COMMANDER JACK HU ✕ 👩‍💼 COMMANDER XIAOMI ]`

---

## 🏛️ 一、三位一體全域強制編排總綱 (Tri-Standard Global Architecture)

凡 PHANToM Grid 參與任何國際黑客松、頂級賽事、技術路演或官方交付，所有產出之**文件（白皮書、簡報 PDF、README、提交文案）**與**影片（實機 Demo 影片、商業路演成片）**，強制以「**文書天卷 ✕ 好萊塢視效 ✕ 官方要求**」三大標準為唯一法定準繩，缺一不可、未達標一律由海關總署硬熔斷退件！

| 支柱維度 | 法定標準源頭 (SSOT 指針) | 適用交付資產 | 核心剛性指標 (Hard Invariants) |
| :--- | :--- | :--- | :--- |
| **📜 第一支柱：<br>文書天卷標準**<br>*(Typesetting Scroll)* | `03_研發專區/PHANTOM_GRID_Typesetting_Scroll/`<br>`STD-SPEC` ＆ `TYPOGRAPHY_GEOMETRY_GUARD.md` | • `01_Specs` 四圖一表白皮書<br>• `04_Slides_PDF` 簡報投影片<br>• `README.md` 與技術手冊<br>• `07_Submission` 提交文案包 | • **Knuth-Plass 動態規劃斷行** ✕ **HarfBuzz OpenType 微觀整形** (`tnum`/`zero`)<br>• **垂直覆蓋率 $\ge 78.0\%$**（`flex_space_balancer` 消滅死黑空洞）<br>• **自頂向下貪婪字級試探**（`42pt ➔ 28pt` 遞減，嚴禁偷懶套最小號）<br>• **統帥銘牌 $\le 68\%$ 寬 ✕ $\ge 48\text{px}$ 安全隔離帶**<br>• **Anti-Mojibake 清洗**：0% `ð, ï, \ufffd` 亂碼、雙軌三位一體 (`.md` + `.mmd` + `.csv`) |
| **🎬 第二支柱：<br>好萊塢視效標準**<br>*(Supreme Hollywood)* | `02_模組專區_Level2_CommonModules/cinema_extension/SPEC_22_SUPREME_HOLLYWOOD.md`<br>`00_System/Standards/VIDEO_1440P_STANDARDS.md` | • `05_DemoVideo` 1440P/4K 實機展示影片<br>• `03_CoverImage` 16:9 視覺封面<br>• 商業路演宣傳母帶 | • **畫幅與色彩**：4K CinemaScope ($3840\times 1600$, 2.39:1) 或 1440P 2K QHD ($2560\times 1440$) @ 60 FPS；**ACES 2.0 ✕ HDR10** 色彩管理<br>• **好采鳥導演 (`GoodHarvestDirector`)**：180° 越軸防護、測地曲率 $e \le 0.08$ 平滑、$1.35\times$ 剛性幾何阻尼<br>• **句子級鎖相零延遲同步 (Rule 59)**：逐句 WAV 實測時長 + `0.250s` 播報氣口，音畫 `0.00ms` 同格點亮<br>• **無縫混音與動態指針**：`-28dB` 環境底噪、50ms 淡入淡出、80ms 交疊、「講到那指到那」向量箭頭追蹤<br>• **廣播級安全帶**：底部保留 **$110\text{px} \sim 135\text{px}$ Title Safe Area**，終端外框 $y \ge 35\text{px}$ 四邊 100% 閉合 |
| **⚖️ 第三支柱：<br>官方賽事要求標準**<br>*(Official Mandate)* | 各賽事 `match_manifest.yaml`<br>`gate-before-ship` 全域技能<br>`CORE_PITFALLS_LEDGER.md` (§3.7) | • `01_Specs` ~ `10_Releases` 全抽屜<br>• Devpost / LabLab / DoraHacks / Kaggle 官方表單與開源倉庫 | • **100% 國際專業純英文 (English-Only)**：8 大送審要素全英文零中文殘留<br>• **官方時長與實機紅線**：影片時長嚴鎖 **2:00 ~ 3:00**（黃金區間 `2:15 ~ 2:45`），**實機 Live Demo 佔比 $> 50\%$**<br>• **提交文案 7 大斷言**：Short Pitch 單行 $\le 280$ 字元、Tags 連字號 (`Hyphenated`)、附 `-b main` 3 行極速復現指令、雙軌時區倒數、公網串流 URL<br>• **防踩雷雙檢**：無痕視窗確證 GitHub/GitLab `Public` (Rule 62)、Live App `Running`、禁回 `no-reply` (Rule 63) |

---

## 📜 二、第一支柱：【文書天卷】文件與簡報編排剛性規範 (Typesetting Scroll Standard)

所有賽事文件（白皮書、Slides PDF、README、提交文案）必須嚴格經由「文書天卷」五層排印標準編排：

1. **Knuth-Plass 斷行與 OpenType 微觀整形 (`PG-MOD-KP-BREAKER` ✕ `PG-MOD-MICRO-SHAPER`)**：
   - 段落排版採用全域動態規劃最佳化（Box / Glue / Penalty），消除孤行（Widows/Orphans）與過度拉伸空白。
   - 數據與跑分強制啟用 OpenType 等寬表格數字（`tnum`）與斜線零（`zero`），代碼區塊強制使用 `JetBrains Mono` / `Consolas` 等寬字體並襯底深藍黑 IDE 背板（`#0B1220`）。
   - 嚴格執行 JIS X 4051 標點禁則（`cjk_punctuation_fence.py`）與清單負縮排 `-1.8em`（`hanging_indent_formatter.py`）。
2. **§3.3 幾何防破框與空間滿版天條 (`TYPOGRAPHY_GEOMETRY_GUARD`)**：
   - **垂直內容覆蓋率 $\ge 78.0\%$**：由 `flex_space_balancer.py` 動態調諧標題、SVG 架構圖、指標卡片與頁尾間距，徹底消滅頁面下半部死黑留白。
   - **自頂向下貪婪字級試探（Anti-Lazy Minimum）**：嚴禁無腦套用最小字號！標題與正文必須由 `42pt ➔ 28pt` 遞減貪婪試探，卡片大標鎖定 $\le 36\text{px}$、兩側保留 $\ge 16\text{px}$ 呼吸邊距；動線軌跡距文字淨空 $\ge 80\text{px}$ 或加裝不透明膠囊背板（Opaque Pill Badge），杜絕切字與破框。
   - **統帥銘牌神聖隔離 (`commander_badge_isolator.py`)**：`Commander Jack Hu` 銘牌寬度控制在 $\le 68\%$ 內，右側與四周強制保留 **$\ge 48\text{px}$** 物理安全隔離區，嚴防吃字截斷。
3. **四圖一表雙軌三位一體編制 (`Rule 57 & 58`)**：
   - **母本內嵌 (`SPEC_XX.md`)**：開篇必備「方案 A 檔案樹狀圖」，接續圖一（拓撲架構）、圖二（生命週期時序，含逾時原子回滾 `Atomic Reclaim` 虛線分支）、圖三（阻尼狀態機）、圖四（安全隔離邊界）與表一（資源防禦矩陣 Markdown 表）。
   - **獨立圖紙抽屜 (`docs/blueprints/`)**：四張 `.mmd` 純 Mermaid 原始碼（零 Markdown 標題、零反引號圍欄）＋ `table1_resource_defense_matrix.csv` 機器合約。
4. **Anti-Mojibake 純淨編碼與直通入口 (`mojibake_filter.py`)**：
   - 全面掃描清洗 `ð, ï, â€, \ufffd` 等 ANSI/Windows-1252 轉碼亂碼（出現率必須為 `0%`）。
   - 簡報封底與交付頁強制內嵌 **高精向量 QR Code（`SCAN TO VERIFY // LIVE REPO`）**、GitHub/GitLab 公開網址與 Live Demo 直通連結。
5. **全域賽事 PDF 簡報命名唯一標準 (`Rule 85` / Universal Tournament PDF Naming Invariant)**：
   - **最高立憲聖諭**：所有對外送審、上傳 Kaggle / Devpost 附件或永久歸檔入 `Permanent_Tournaments_Vault` 之 PDF 簡報，**嚴禁使用 `slides.pdf`、`pitch_deck.pdf` 等通用匿名檔名**！
   - **唯一法定命名格式**：
     `PHANToM_GRID_<賽事關鍵字/標籤>_<主題/模組>_Official_Deck.pdf`
     *(例如：`PHANToM_GRID_IEEE_BigData_CHI_Bench_Official_Deck.pdf`、`PHANToM_GRID_ARC_Prize_2026_Official_Deck.pdf`)*
   - **海關 Gate-Before-Ship 雙簽門禁**：本地抽屜可保留 `slides.pdf` 作為通用自動化編譯目標，但送件交付清單必須包含符合此全稱格式之正式交付檔，否則海關一律物理熔斷退件！
6. **簡報投影片主標題雙行字中與防撞框天條 (`Rule 90` / Slide Title 2-Line Auto-Centering Invariant)**：
   - 投影片第一頁主標題字串長度 > 45 字元時，嚴禁單行硬排導致右端碰觸外框或切字（如 `...Operations Eng` 碰框）。
   - 強制採用語意拆解為 2 行並居中對齊（Line 1 & Line 2 Centered），單行寬度 <= 600pt，左右強制保留 >= 60pt 安全呼吸淨空。

---

## 🎬 三、第二支柱：【好萊塢視效】影片編排與廣播級母帶規範 (Hollywood Cinema Standard)

所有賽事演示影片與路演成片必須結合 `PG-MOD-CINEMA-SUPREME (SPEC_22_SUPREME_HOLLYWOOD)` 電影工業標準與 `STD-VIDEO` 廣播級規範：

1. **好萊塢院線級畫質、色彩與運鏡 (`SPEC_22_SUPREME_HOLLYWOOD`)**：
   - **解析度與幀率**：實機展示統一採用 **$2560 \times 1440$ (1440P 2K QHD, 16:9)** 或院線級 **4K CinemaScope ($3840 \times 1600$, 2.39:1)** @ **60.000 FPS**（流暢零撕裂，編碼採用 VP09 / AV01 / H.264 High Profile，碼率 $12 \sim 18\text{ Mbps}$）。
   - **色彩與光影**：對齊 **ACES 2.0 (`ACEScg / AP0 / AP1`) ✕ ASC-CDL ✕ HDR10** 高動態對比規範，深色賽博背板搭配霓虹金黃（`#FACC15` / `#F59E0B`）與科技青（`#38BDF8`）高亮視覺錨點。
   - **好采鳥導演運鏡與幾何阻尼 (`GoodHarvestDirector`)**：嚴守 180° 越軸防護；運鏡測地曲率 $e \le 0.08$ 標稱平滑，當 $0.08 < e \le 0.15$ 時自動注入 **$1.35\times$ 剛性幾何阻尼**；多卡 NCCL 雙流重疊遮蔽率 $\ge 85\%$，峰值顯存嚴控於 `50.0 GiB` 內，渲染畢執行 2-Pass ZDR 物理置零（`0.00 MB` 殘留）。
2. **句子級鎖相零延遲音畫咬合与無縫混音 (`Rule 59` ✕ `Anti-Lazy Minimum`)**：
   - **嚴禁幕次盲目均分**：每一幕（Act）內之旁白必須按「單句（Sentence）」獨立切片合成 WAV，並以 `ffprobe` 精確探測各句毫秒級真實時長。
   - **專業播報氣口与底噪墊音**：句與句之間精確插入 `0.250s` 立體聲微靜音氣口（Acoustic Breath Gap），幕尾保留 `1.20s` 呼吸緩衝；全程執行 **50ms 邊界淡入淡出、80ms 跨幕平滑交疊，並鋪設 `-28dB` 科技環境底噪墊音**，徹底杜絕 0 分貝死寂、突發爆音與音畫延遲脫節。
   - **首音節 `0.00ms` 同格點亮**：語音吐出第一個音節的瞬間，底部字幕與畫面動態指標必須同格零延遲切換（$\Delta t \le 15\text{ms}$）。
3. **「講到那指到那」與廣播級安全版面 (`STD-VIDEO` ✕ 五幕結構 ✕ 統帥定板全域規範)**：
   - **五幕黃金結構（5-Act Standard）**：Act 1 典範轉移（開場前 2~3 秒純淨展示大氣封面，字幕淡出防打架）➔ Act 2 零按鍵派工與架構拆解 ➔ Act 3 實機終端運行與官方驗證高潮 ➔ Act 4 混沌壓測與安全門禁 ➔ Act 5 戰果總盤與開源驗收入口。
   - **終端機日誌容器 (`Terminal Telemetry Container`) 幾何規格**：
     - 外框：`[40, 135, 1270, 825]`（寬度 1230px，黑底 `#060910`，天藍邊框 `#38BDF8` 2px）。
     - 頂部標題 Bar：高 55px，**標題字級鎖定 `30pt Bold` 青色 `#00E5FF`**，坐標 `(60, 147)` 垂直居中。
     - 日誌串流（Log Stream）：**字級鎖定 `25pt` Consolas 等寬字體**，垂直步進 `70px`；高亮行套深海藍底色塊（`#102037`）並附青色向量箭頭，文字純白 `#FFFFFF`，未選取行淺灰 `#94A3B8`。
   - **底部字幕安全區 (`Teleprompter Safe Area`) 統帥定板規範**：
     - 外框包覆：`[30, 835, 1890, 1040]`（深藍黑底 `#0B0F19`，發光青邊 2px）。
     - **左翼橙色標頭**：`▶ [AI NARRATOR]...`，**字級 `25pt Bold`**，坐標 `(40, 854)` ➔ `(935, 877)`。
     - **右翼音軌標籤**：`AUDIO TRACK: en-US-ChristopherNeural`，**字級 `20pt Bold Consolas`**，坐標 `(1464, 854)` ➔ `(1860, 872)`（與左翼橫向保留 529px 淨空，徹底消滅重疊）。
     - **中間逐字稿字幕**：**單行全景滿血 `42pt Bold` 純白（`#FFFFFF`）**，坐標 `(60, 915)`，**嚴禁二段折行**！
     - **統帥防偽銘牌**：`Solo Architect: Commander Jack Hu | ...`，**字級 `28pt Bold`**，坐標 `(60, 975)` ➔ `(1267, 1001)`，距底緣保留 **$\ge 105\text{px}$ Title Safe Area 避雷帶**，完全免疫播放器進度條遮擋！
   - **右側四象限遙測卡片**：`[1290, 135]` ➔ `[1880, 825]`，四張卡片垂直排列（Latency 0.56ms, Load 40.0%, FSM State, ZDR 0.000000 MB），數值 36pt 醒目配色。

---

## ⚖️ 四、第三支柱：【官方賽事要求】100% 合規與海關雙簽門禁 (Official Tournament Standard)

每一場賽事從立案、封裝到最終送件，必須 100% 對齊主辦單位官方規章與 `gate-before-ship` 海關檢驗：

1. **動態賽事畫像與 10 大標準抽屜 (`match_manifest.yaml`)**：
   - 立案時由第三辦公室（小馬指揮官 ✕ 小開先鋒官）依據官方賽題規章建立 `match_manifest.yaml`，精確宣告必填交付資產（`01_Specs`、`02_SourceCode`、`03_CoverImage`、`04_Slides_PDF`、`05_DemoVideo`、`06_LiveApp`、`07_SubmissionPackage` 至 `10_Releases`）。
   - 嚴格對齊官方指定硬體/軟體生態標籤（如 AWS、NVIDIA、Solana Token-2022、AMD ROCm、GitLab、Qloo 等）、評分權重（Judging Criteria）與檔案大小/格式限制。
2. **國際賽事 100% 全英文交付鐵律 (`Rule 30`)**：
   - 凡國際賽事對外送審之全部資產（標題前綴統一 `PHANTOM GRID :: `、Short Pitch、Long Description、16:9 封面圖、Slides PDF、Demo 影片英文神經語音旁白 `en-US-ChristopherNeural` / `en-US-EricNeural`、英文字幕、GitHub `README.md`、Live Demo UI）強制 **100% Professional English**，海關若檢出任何殘留中文字或亂碼，直接一票否決熔斷！
3. **官方影片時長與實機演示佔比紅線 (`Rule 31 & 34`)**：
   - 影片總時長強制落在官方規定之 **2 分 00 秒 ~ 3 分 00 秒**（黃金控制區間 **2 分 15 秒 ~ 2 分 45 秒**，除非特定賽事官方明文規定 60 秒短片賽制則依 `match_manifest.yaml` 鎖定 52~58 秒）。
   - **實機操作畫面（Live Demo / 終端真實運行 / Web UI 實測）佔比強制 $> 50\%$**，嚴禁純投影片輪播！
   - 提前備妥公開串流網址（YouTube Unlisted / Loom / Hugging Face / Google Drive Public URL）寫入提交文案包，嚴禁只留本機 `.mp4` 路徑。
4. **官方提交文案包七大剛性斷言 (`test_submission_package.py` / `Rule 36`)**：
   - ① **Emoji 轉碼安全**：一鍵複製區 100% 純淨 ASCII/UTF-8，零 `ðŸ` 亂碼；
   - ② **單行防溢出**：Short Pitch 標記 `[Plain Text / One-Line Copy]`，零換行符且嚴格 `<= 280` 字元；
   - ③ **標籤防拆散**：Tags 多詞項目強制使用連字號（Hyphen `-`）連接，嚴禁空格斷詞；
   - ④ **快速復現指令**：長文末尾強制提供指定 `-b main` 之 3 行極速終端復現指令；
   - ⑤ **規格與時差看板**：頂部設立官方截止時間（PT/UTC）與台灣時間（UTC+8）雙軌精確倒數看板；
   - ⑥ **統帥聯絡銘牌**：文末完整列出 `[Field 9] Team & Contact`（Solo Architect: Commander Jack Hu）；
   - ⑦ **外部資產探活**：無痕視窗確證 GitHub / GitLab Repo 為 `Public`（遵循 `Rule 62` 群組解鎖 SOP），確證線上 Live Demo 為 `Running` 喚醒狀態（`GET /healthz == 200 OK`），且官方溝通嚴守 `Rule 63` 禁回 `no-reply` 信箱。
5. **海關 Gate-Before-Ship 自動化驗收與統帥雙簽 (`audit_match_deliverables.py`)**：
   - 送件前強制執行 `test_specs_audit.py`、`test_source_code.py`（1,500 次混沌壓測 + ZDR `0.00MB`）、`test_cover_image.py`、`test_slides_pdf_audit.py`、`test_video_1440p_audit.py`、`test_live_app_closure.py`、`test_submission_package.py`。
   - 全部宣告項目必須 **100% 全綠 `[✅ PASS]`**，由正任指揮官兼海關總署長小米簽發 `PG-RECEIPT-0x...` 並呈報最高統帥 Jack Hu（霸丸哥）蓋下 `RELEASE_SEAL` 大印，始得正式送件！
6. **全域賽事 GitHub 倉庫 10 大標準抽屜對齊與免傳二進位天條 (`Rule 91` / Universal Tournament GitHub 10-Drawer Parity)**：
   - **最高立憲聖諭**：所有賽事發布之 GitHub 倉庫，目錄個數與結構必須與 Google Drive `01_賽事專區` 100% 同構對齊！
   - **10 大抽屜強制全員在線**：GitHub 頂層必須完整展示 `01_Specs` 至 `10_Releases` 全部 10 個標準抽屜，嚴禁任何抽屜因空目錄而被 Git 自動隱匿！
   - **二進位輕量化免傳原則**：除影片檔案（`*.mp4`）與簡報 PDF 檔案（`*.pdf`）不上傳外，其餘所有抽屜的規格、源碼、封面、文案、筆記本、混沌測試報告與收執憑證全部必須 100% 實體上傳。
   - **04 與 05 輕量導引**：`04_Slides_PDF` 與 `05_DemoVideo_1440P` 抽屜內必須內建 `README.md`，清楚標註 PDF 存放於永久金庫及提交附件，影片提供 YouTube 官方公開串流網址與 1440P 規格。
   - **海關遠端探活門禁**：海關在發布前強制執行 `gh api repos/<owner>/<repo>/contents`，斷言 10 個抽屜全數存在且 `.mp4`/`.pdf` 為 0，始得通關！

---

## 🛡️ 五、最高統帥親裁四大必守鋼印動作與全量自動化測試門禁 (Four Mandatory Actions & Test Gates)

> **最高統帥 Jack Hu（霸丸哥）2026-10-26 親裁聖諭**：  
> 「為必避重覆發生同樣的問題，所以需新增幾個動作：  
> ① 封面要 PNG 檔要滿版！  
> ② PDF 資料夾中要有 PDF 檔滿 10 頁！  
> ③ 1440P 資料夾要有 MP4 檔！  
> ④ 所有的文件和檔案內容全英文，不可有中文字出現！  
> 把這些全部列入賽事必須遵守的規則，並把這些全部列入測試項目中！」

### 1. 🖼️ 動作一：封面 PNG 滿版門禁 (Full-Bleed Cover PNG Invariant)
- **實體檔案路徑**：`03_CoverImage_16x9/cover_16x9.png` 必須實體存在且大小 $> 10\text{KB}$。
- **畫幅與解析度**：必須符合 16:9 黃金比例（`1920x1080` 或 `2560x1440` 2K QHD），長寬比誤差 $\le 0.01$。
- **100% 滿版 (Full Bleed)**：全畫布坐標 $(0,0)$ 至 $(W-1, H-1)$ 必須有實體背景渲染，嚴禁純白預設邊界（White Border）、嚴禁黑條裁切（Letterbox/Pillarbox）、嚴禁捲軸空洞。
- **統帥神聖銘牌**：銘牌寬度 $\le 68\%$ 且留 $\ge 48\text{px}$ 邊界安全隔離帶。
- **官方模板體系 (Master Cover Templates)**：封面強制依據官方標準模板庫（`MOD-COVER-TEMPLATE-XX` 系列）設定；當前啟用首套母模 `MOD-COVER-TEMPLATE-01`（雙區域高密度 HUD 旗艦模板）。模板庫由最高統帥親自指導並將陸續動態擴充（如演算法理論型、極簡論文型、多模態視覺型），嚴禁擅自手刻散裝排版！

### 2. 📑 動作二：簡報 PDF 滿 10 頁門禁 (Exact 10-Page Slides PDF Invariant)
- **實體檔案路徑**：`04_Slides_PDF/slides.pdf` 必須實體存在且大小 $> 10\text{KB}$。
- **實體頁數嚴格鎖死 10 頁**：`pypdf.PdfReader` 檢驗頁數必須精確為 **10 頁**（`len(pages) == 10`），少一頁或多一頁均判定重大違規並立即熔斷！
- **母本 HTML 10 頁規範**：`04_Slides_PDF/slides.html` 必須精確具備 10 個 `<div class="slide">` 區塊，垂直內容覆蓋率 $\ge 78.0\%$，採用文書天卷標準消滅死黑留白。

### 3. 🎬 動作三：1440P 示範影片 MP4 門禁 (1440P Demo Video MP4 Invariant)
- **實體檔案路徑**：`05_DemoVideo_1440P/demo_video_1440p.mp4` 必須實體存在且大小 $> 500\text{KB}$。
- **好萊塢視效規格**：解析度必須為 1440P ($2560\times 1440$) 或 1080P ($1920\times 1080$)，60 FPS / 30 FPS。
- **時長與演示佔比**：嚴鎖官方 2:00 ~ 3:00（黃金 `2:15 ~ 2:45`），實機 Live Demo 佔比 $> 50\%$。
- **神經鎖相配音**：Edge-TTS `en-US-ChristopherNeural` 逐句鎖相 0.00ms 延遲點亮，鋪設 `-28dB` 環境底噪。

### 4. 🔤 動作四：全域檔案內容 100% 純英文無中文字天條 (0% Chinese Invariant)
- **零中文硬邊界**：賽事專案目錄內所有對外公開交付之檔案（包含 `*.md`, `*.yaml`, `*.yml`, `*.html`, `*.py`, `*.json`, `*.txt`, `*.mmd`, `*.csv`），**全面嚴禁出現任何中文字元（Regex `[\u4e00-\u9fff]` 檢出數必須為 0）**！
- **全域命名規範**：專案、簡報、文案、影片之英文標題一律以 `PHANTOM GRID :: ` 前綴。

### 5. 🧪 全量自動化測試項目互鎖 (Automated Test Gate Invariant)
- 上述四大動作全部寫入自動化測試項目：
  1. `test_cover_image.py`：斷言 PNG 存在、16:9、滿版（非純白邊、非純黑邊）。
  2. `test_slides_pdf_audit.py`：斷言 PDF 存在且頁數精確等於 10 頁。
  3. `test_video_1440p_audit.py`：斷言 MP4 存在且大小 $> 500\text{KB}$。
  4. `test_tournament_compliance_gate.py`：海關全域門禁全面掃描全目錄檔案，斷言中文字元數為 0，且上述三大資產全數到位！
- 凡任一測試未通過，海關總署一律阻斷交卷，嚴防暗礁！


---

## 🎖️ 四、新增賽事與影片全域剛性法典 (Rules 85 ~ 95)

### 1. [RULE-85] 賽事 PDF 簡報專屬官方命名天條 (Universal Tournament PDF Naming)
所有對外送審與歸檔入金庫之簡報 PDF，嚴禁使用 `slides.pdf`、`pitch_deck.pdf` 等通用匿名檔名；強制採用專屬命名格式：`PHANToM_GRID_<賽事標籤>_<主題>_Official_Deck.pdf`。

### 2. [RULE-86] 好萊塢影片結尾防腰斬與全域官方閉幕詞天條 (Video Outro Audio Truncation Defense & Official Closing Mandate)
最終成片合成嚴禁使用 ffmpeg `-shortest` 旗標；影像幀必須精確對齊音訊秒數並注入 `+4.0s` 呼吸緩衝墊音與靜止畫面。第五幕結尾強制由旁白正式宣讀官方閉幕詞：`"This concludes our formal presentation for the [Tournament Name]. This project was architected and led by PHANToM GRID Leader Jack Hu, and produced by Commander Xiaomi. Thank you for listening to this presentation."`

### 3. [RULE-87] 影片焦點卡片純向量指針與防破框天條 (Video Focus Card Text Overflow & Pure Vector Pointer Invariant)
看盤標題字級嚴格限制在 `24pt ~ 26pt`，右側保留 >= 150px 呼吸安全淨空，嚴禁碰框破框。嚴禁在文字中裸寫 Unicode 箭頭符號（如 `▶`），指針一律採用 PIL / SVG 多邊形坐標繪製高精純向量三角形（`draw_vector_pointer`），徹底消滅字庫缺失引起的 `□` 豆腐塊亂碼。

### 4. [RULE-88] Windows SAPI 乾淨文字與自然音標轉譯天條 (Windows SAPI Clean Text & Natural Phonics Transliteration)
禁止 XML/SSML 標籤裸傳本機 SAPI；縮寫強制使用自然英文發音音標轉譯（如 `Chai Bench`, `E H R`, `Fire`, `A Sil D`, `Z D R`）；分段音訊長度強制以 `ffprobe` 實測。

### 5. [RULE-89] Mermaid 節點引號內真實換行與箭頭實體防破壞天條 (Mermaid In-Quote Newline & Arrow Entity Defense)
Mermaid 節點文字引號內嚴禁包含任何真實換行符（強制使用 `<br/>` 標籤）；節點文字描述中若需表達「走向」或「置換」，強制使用英文單字 `to`，杜絕在引號內硬寫 `->`。

### 6. [RULE-90] 簡報投影片主標題雙行置中與防撞框天條 (Slide Title 2-Line Auto-Centering Invariant)
投影片第一頁主標題字串長度 > 45 字元時，強制採用語意拆解為 2 行並居中對齊（Line 1 & Line 2 Centered），單行寬度 <= 600pt，左右強制保留 >= 60pt 安全呼吸淨空。

### 7. [RULE-91] 全域賽事 GitHub 倉庫 10 大標準抽屜對齊與免傳二進位天條 (Universal Tournament GitHub 10-Drawer Parity)
GitHub 頂層必須完整展示 `01_Specs` 至 `10_Releases` 全部 10 個標準抽屜，嚴禁任何抽屜因空目錄而被隱匿；`.mp4` 影片與 `.pdf` 簡報不上傳（改由 04/05 `README.md` 指針導引），其餘代碼、規格、筆記本、混沌報告 100% 實體上傳。

### 8. [RULE-92] 演示影片逐字稿 100% 絕對對齊與 0.20s 視效前置防搶拍天條 (Video Teleprompter Verbatim Parity & Visual Pre-roll Lead)
提詞字幕 (`subtitle`) 必須與旁白語音文本 (`spoken`) 100% 逐字逐詞完全一致，嚴禁剪裁刪減；字幕必須在語音發出前 `0.15s ~ 0.20s` 提前點亮常駐；換氣間隙當句字幕持續常駐不閃爍。

### 9. [RULE-93] 全時段 -28dB 科技環境底噪墊音與零分貝死寂消除天條 (Continuous -28dB Tech Ambient Sound Bed & Zero Dead Silence)
全片時序從第 0.00 秒至最後一毫秒全程鋪設連續不斷的科幻環境低頻微底噪（`-28dB`），換氣氣口與切版過場平穩發聲，徹底消滅 0 分貝死寂；每句音訊邊界施加 50ms 淡入淡出消除微爆音。

### 10. [RULE-94] 單軌一體化無縫連續時序與零 AAC 漂移天條 (Single-Pass Frame-Locked Continuous Timeline)
全片所有幕次的所有影格與音軌在單一全域時序狀態機下統一連續計算排程，單次 Lanczos 編碼直出 1440P，根絕分段拼接導致的 AAC 封包邊界時間戳累積漂移。

### 11. [RULE-95] 演示影片看板與終端遙測字級階層天條 (Video Telemetry & HUD Typography Contrast)
左側主標題 $\ge 38\text{pt}$、右看板標題 $\ge 33\text{pt}$、項目大標 $\ge 40\text{pt}$、內文 $\ge 30\text{pt}$、TUI 數據 $\ge 20\text{pt}$ 等寬、關鍵數值 $\ge 23\text{pt}$ 粗體等寬。
