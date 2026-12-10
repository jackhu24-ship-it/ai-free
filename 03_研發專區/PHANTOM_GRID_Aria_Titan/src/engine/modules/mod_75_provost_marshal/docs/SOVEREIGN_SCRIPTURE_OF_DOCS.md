# PHANToM Grid 文書天卷 (The Sovereign Scripture of Documentation)
> **立法宗旨**：消滅一切格式幻覺、語法破版、牛頭不對馬嘴與殭屍檔案。凡不合此天卷者，視同系統熔斷！

---

## 第一章：檔案存在性與生命力天條
1. **零位元組禁令**：嚴禁任何 0-byte 檔案進入版本控制（除 `.gitkeep` 佔位保全外）。
2. **飽滿度規範**：凡掛名 `SPEC_`、`README` 之白皮書，內文扣除標題後字數不得低於 500 字，徹底杜絕佔位殭屍檔。
3. **無損指針律**：任何被文件引用的路徑（例如 `src/runner.py`），該路徑於硬碟之實體必須 100% 存在，嚴禁懸空指針。

---

## 第二章：四圖一表神聖排版律
1. **圖表封閉律**：所有 Mermaid 圖表必須使用 ```mermaid 獨立開頭，且括號、引號、箭頭語法必須完全閉合，嚴禁中文全形符號混入箭頭。
2. **表格垂直律**：所有 Markdown 表格必須具備前後邊界管道符 `|`，欄位數量必須由標頭決定，後續每列之 `|` 數量必須完全等價，嚴禁破表格。
3. **無損渲染律**：禁止在表格儲存格內混入未跳脫之角括號符號以防 HTML 解析器崩潰。

---

## 第三章：代碼-文件神聖對齊律
1. **四階段同構律**：白皮書宣稱有四大階段（Ingress, Staging, Compute, Governance），代碼中之 Runner 必須具備同名私有函數（`_phase1_ingress`, `_phase2_staging`, `_phase3_compute`, `_phase4_governance`）。
2. **實體斷言律**：白皮書宣稱具備 50GB 熔斷與 ZDR 銷毀，測試套件中必須包含其實體斷言測試，嚴禁紙上指標。

---

## 第四章：國際官方交付物純英天條 (LEX_ASCII_SOVEREIGN_ONLY)
1. **全域官方資產純英律 (Strict International English Standard)**：
   凡屬於官方送件與對外交付之檔案：包括根目錄 `README.md`、`docs/SPEC_*.md`、`TABLE_*.md`、所有原始碼（`.py`, `.rs`, `.sh`, `.yaml`）、Git 提交訊息（Commit Messages）、以及演示影片之下三分字幕（Subtitles / Teleprompter），絕對嚴禁出現任何中文字元（`\u4e00-\u9fff`）或全形標點符號！
2. **全形標點物理銷毀律 (Full-Width Punctuation Purge)**：
   嚴禁 `，`、`、`、`。`、`：`、`；`、`「`、`」`、`（`、`）` 等全形字符出現在任何配置、圖表與代碼中。所有標點一律使用標準半形 ASCII（`,`, `.`, `:`, `;`, `""`, `()`）。
3. **內部中文隔離抽屜 (Internal Command Isolation Drawer)**：
   中文架構筆記與指揮官工作令，僅允許封閉存放於內部專用抽屜（`docs/internal_tw/` 或 `docs/zh_cn/`），嚴禁流入任何對外提交（Public Submission）之管線與資產包中！

---

## 第五章：全天候螢幕視網膜穿透與字模天條 (Screen-Agnostic Retina Standard)

### 第一條：13 吋半屏（7 吋有效視窗）極限基準律
全域任何官方送件之 Slide Deck、UI 介面截圖、示範影片與多媒體產物，其設計基準環境一律強制假設為「13.3 吋 MacBook Air 左右分割畫面（有效寬度約 800px ~ 960px，對角線約 7 吋）」。
任何在此等效視窗下需「瞇眼辨識」、「放大閱讀」或「字體模糊」之產物，一律視為重大工程事故，憲兵立即駁回！

### 第二條：簡報投影片（Slide Deck）階層字級剛性天條
嚴禁任何憑感覺排版之行為，所有 Slide 元素必須嚴格鎖死以下階層字級（以 1920x1080 畫布為基準）：

| 元素階層 (Hierarchy) | 最小硬性字級 (Hard Floor) | 建議字重 (Weight) | 違規熔斷門禁 (Hard Gate) |
| :--- | :--- | :--- | :--- |
| **第一階：投影片主標題 (Slide Title)** | $\ge 44\text{ pt}$ | Bold / Heavy (700~900) | $< 40\text{ pt}$ 直接中斷 |
| **第二階：痛點 / 財務 / TAM 核心數字** | $\ge 36\text{ pt}$ | ExtraBold (800) | $< 32\text{ pt}$ 直接中斷 |
| **第三階：正文主張 (Key Assertions)** | $\ge 24\text{ pt}$ | Medium / Bold (500~700) | $< 20\text{ pt}$ 直接中斷 |
| **第四階：架構標籤與次要註解** | $\ge 18\text{ pt}$ | Regular (400) | $< 18\text{ pt}$ 絕對天條（嚴禁螞蟻字） |

### 第三條：影片動態字模與好萊塢安全框天條
1. **80% Title Safe 絕對邊界**：
   - 畫布四周各保留 10% 物理邊界（在 1080p 畫面下，左右各留 192px，上下各留 108px，安全區為 `[192, 108]` 至 `[1728, 972]`）。
   - 任何文字、字幕、Logo、標籤的 bounding box 只要座標超出此區域，直接判定為「可能被手機黑邊或播放器 UI 遮擋」，憲兵強制退件！
2. **下三分字幕（Lower Third）高穿透規範**：
   - 單行垂直高度必須佔畫面總高度之 **4.5% ～ 5.5%**（1080p 下約 48px ~ 60px，1440p 下約 64px ~ 80px）。
   - 必須配備 35% 不透明度黑底微漸層 或 2px 高斯擴散黑邊陰影，保證在白色背景下依然 100% 穿透清晰！

---

## 第六章：賽規映射與全域數值唯一真理源天條 (Rules-Mapping & Numeric SSOT Standard)

### 第一條：官方賽事規章強制映射律 (Official Rule-Mapping Checklist)
1. **暗樁逆向分解**：開賽第一動，必須將官方比賽的 Submission Guidelines、特定 Badge 圖示、Sponsorship 聲明、指定模型/SDK 與 Hashtag 標籤完整提取為 `match_manifest.yaml` / 規格清單。
2. **百分之百命中門禁**：MOD_75 憲兵強制執行正則命中審查，官方要求出現之關鍵字（如官方贊助商 API、指定 Tag、開源 License 類型）在根目錄 `README.md` 與交付包中必須 **100% 命中**；漏掉任一項直接執行 ASIL-D E-STOP 阻斷！

### 第二條：全局數值唯一真理源與代數自洽律 (Global Numeric SSOT & Algebraic Consistency)
1. **唯一真理源定錨 (SSOT Anchor)**：專案的所有核心關鍵數值（TAM 市場規模、基準延遲 SLA、單次 Token 成本、目標客群人數、收費模型乘數），**統一鎖死宣告在 `TABLE_01_DEFENSE_MATRIX.md`**，嚴禁在不同文件裡各自手打數字。
2. **零衝突與代數自洽律**：簡報（Slide）、提詞稿（Teleprompter）、規格白皮書（SPEC）與測試代碼中的數值，必須與 SSOT 100% 吻合；財務與延遲公式必須通過端到端代數校驗（例如：TAM 100 億、市佔 1%、ARR 必須精確為 1 億美元，嚴禁算錯數學前後矛盾），徹底杜絕被評審挑刺穿幫！



