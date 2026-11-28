# TABLE_01_DEFENSE_MATRIX.md
## 全階段資源調配與防禦矩陣表 (Full-Phase Defense Matrix)

| 執行階段 (Phase) | 核心算子與模組 (Module / Kernel) | 資源與參數配置 (Resource Spec) | 致命失分/故障模式 (Anti-Pattern) | 門禁守衛與防禦標準 (Hard Gate) | 阻尼與修正策略 (Damping & Recovery) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress** | Intent Router & Market Grounder | 中文口令映射、市場數據來源標註 | 數據無出處（幻覺）、忘記模組代號 | 每筆市場數據強制標註來源年份或推算公式 | 自動標記 [待填入] 區間或啟動連網檢索 |
| **Phase 2: Staging** | templates_vault Skin Loader | 瑞士極簡白 / 黑金高奢 / 賽博曜石 | 骨肉耦合、換主題導致版面崩潰 | 100% 離線零外部 CDN 依賴單檔 HTML | 載入經過驗證的純淨 CSS 變數空殼 |
| **Phase 3: Compute** | report_synthesizer & MOD_74 | 16:9 (1280x720)、85/10/5 克制律 | 單頁塞滿文字、色彩雜亂、多出空白頁 | 單頁 $\le$ 5 節點、字級 $\ge$ 18pt、嚴格 10/12 頁 | 啟動 1.35x 文字壓縮阻尼與強制分頁鎖定 |
| **Phase 4: Governance** | ZDR & WORM Guard | 2-Pass 實體清理與指紋簽章 | 客戶機密財務資料殘留於暫存區 | 敏感殘留量 = 0.00 MB，WORM 簽收 | 執行強制實體覆寫並鎖定交付閘門 |
