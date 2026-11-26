# PG-MOD-SAMPLER-ENGINE: 防禦矩陣與資源調配表

| 執行階段 (Phase) | 核心算子與模組 (Module / Kernel) | 資源與參數配置 (Resource Spec) | 致命失分/故障模式 (Anti-Pattern) | 門禁守衛與防禦標準 (Hard Gate) | 阻尼與修正策略 (Damping & Recovery) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress** | Entropy & Anomaly Probe | 環形緩衝區 64MB，滑動窗口 3 秒 | 誤報率過高導致全量採樣、磁碟塞滿 | 觸發閥值：信心分 $<0.85$ 或熵值超標 | 自動提高判定閥值並開啟採樣冷卻時間（10 秒） |
| **Phase 2: Staging** | Context Slicer & Packager | 單顆採樣膠囊限制 $\le 5\,\text{MB}$ | 抓取過長上下文導致 VRAM 暴增 | 切片大小 $\le 5\,\text{MB}$，處理時間 $\le 20\,\text{ms}$ | 截斷非關鍵張量，僅保留幾何頂點與關鍵 Token |
| **Phase 3: Compute** | Privacy Scrubber Kernel | 特徵去識別化、純量歸一化 | 洩漏車載機敏訊號或私有圖紙明文 | 100% 格式合規，機敏欄位剝離 | 啟動 1.35x 剛性幾何阻尼與遮蔽重試 |
| **Phase 4: Governance** | 2-Pass ZDR Memory Purge | 2-Pass 實體清零（0xAA $\to$ 0x00） | 暫存切片未釋放、殘留未清理 | 殘留量 $= 0.00\,\text{MB}$，WORM 簽章 | 執行強制抹除並鎖定檔案控制碼（File Handle） |
