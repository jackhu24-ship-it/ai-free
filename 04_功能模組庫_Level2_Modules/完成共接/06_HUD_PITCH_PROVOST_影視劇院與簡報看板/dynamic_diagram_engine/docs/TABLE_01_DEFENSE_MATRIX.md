# 表一：全階段資源調配與防禦矩陣表 (TABLE_01_DEFENSE_MATRIX.md)
> 模組：PG-MOD-31-DYNAMIC-DIAGRAM (互動式動態圖表生成引擎)  
> 標準：PHANToM Grid 母庫四圖一表無損立憲

| 執行階段 (Phase) | 核心算子與模組 (Module / Kernel) | 資源與參數配置 (Resource Spec) | 致命失分/故障模式 (Anti-Pattern) | 門禁守衛與防禦標準 (Hard Gate) | 阻尼與修正策略 (Damping & Recovery) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress** | AST Schema Validator | JSON 結構校驗、支援 6 大圖表類型 | 孤立懸空節點、循環死鎖邊、空負載 | 節點數 1∼60，拓撲結構 100% 閉合 | 自動剔除無效孤立邊並回退標準模板 |
| **Phase 2: Staging** | Collision & Isometric Solver | 2D 力導向 / 2.5D 等距投影矩陣 | 文字框重疊破版、連線貫穿節點主體 | 邊界框重疊率 = 0.00%，視窗自適應 | 啟動 1.35x 節點間距擴張阻尼重排 |
| **Phase 3: Compute** | Standalone HTML/SVG Synthesizer | 零外部 CDN 依賴、CSS/SVG 流動粒子 | 離線環境斷網白屏、動畫卡頓掉幀 | 單檔獨立可執行，渲染幀率 >= 60FPS | 關閉高耗能濾鏡並降採樣動畫粒子數 |
| **Phase 4: Governance** | ZDR & WORM Audit Guard | 2-Pass 覆寫（0xAA -> 0x00）與簽章 | 敏感架構資料殘留記憶體、審計遺失 | 敏感殘留量 = 0.00MB，WORM 簽收 | 強制執行實體位元覆寫並鎖定輸出閘門 |
