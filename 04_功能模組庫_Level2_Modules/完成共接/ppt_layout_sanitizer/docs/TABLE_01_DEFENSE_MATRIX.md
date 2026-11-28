# 表一：PG-MOD-53 全階段資源調配與防禦矩陣表

| 階段 (Phase) | 節點名稱 | 核心演算法與操作 | 臨界風險邊界 | 硬門禁驗收標準 (Pass Gate) |
| :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress** | 佔位符與幽靈框審計 | 解析 `.pptx` OpenXML，盤點 `<p:ph>`、空幽靈框、`normAutofit`/`spAutoFit` 與字級違規 | 非法路徑、損毀 ZIP/XML、NaN/負數座標 | 非法檔案即刻熔斷；產出完整審計計數 |
| **Phase 2: Staging** | 空白母片定位與原檔定格 | SHA-256 唯讀快照備份、鎖定 0 佔位符 Blank Layout、檢核顯存水位 | 顯存 $\ge 50.0\text{GB}$ 或遺失 Blank Layout | VRAM $< 50.0\text{GB}$；原檔 SHA-256 存證完畢 |
| **Phase 3: Compute** | 無漂移獨立文字方塊重構 | 拆除全頁 `<p:ph>` 與幽靈框；以 `MSO_AUTO_SIZE.NONE` 重建獨立文字方塊並套用 Blank Layout | 舊文字跑版、文字方塊重疊、字級過小 | 標題 $\ge 40\text{pt}$、內文 $\ge 18\text{pt}$、80% 安全框、重疊套用 $1.35\times$ 剛性阻尼 |
| **Phase 4: Governance** | 後置不變量與 3-Pass ZDR | 複檢輸出 `.pptx` 零殘留佔位符；3-Pass (`0xAA->0x55->0x00`) 銷毀暫存並寫入 WORM 收執 | 暫存資料殘留或漏清佔位符 | `placeholders == 0`、`autofit == 0`、ZDR 殘留 `0.00 MB`、WORM SHA-256 簽核 |
