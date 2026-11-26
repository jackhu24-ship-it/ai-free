# 表一：全階段資源調配與防禦矩陣表 (TABLE_01_DEFENSE_MATRIX.md)
> 模組：PHANToM Grid Master Sovereign Architecture (三區自治母架構)  
> 標準：PHANToM Grid 母庫四圖一表無損立憲

| 執行階段 (Phase) | 核心算子與模組 (Module / Kernel) | 資源與參數配置 (Resource Spec) | 致命失分/故障模式 (Anti-Pattern) | 門禁守衛標準 (Hard Gate) | 阻尼與修正策略 (Damping & Recovery) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress** | Spec-First Architect (Gemini ✕ NotebookLM) | Markdown/PDF/URL 轉譯, 純英天條校驗 | 參數量溢出、非純英字元混入 | 100% 語義合規與純 ASCII 檢核 | 自動過濾噪聲並回退標準結構 |
| **Phase 2: Staging** | LAW-ENG-09 Mirror Sandbox | C 槽高速本地隔離區、Pydantic v2 強型別 | 檔案路徑懸空、G 槽同步延遲鎖定 | 實體抽屜與規格檔案存在性驗收 | 自動建立標準 7 大抽屜與 16:9 封面 |
| **Phase 3: Compute** | SIMD Vectorizer & Inference Core (Rust) | 零垃圾回收（GC-free）、微秒級自回歸算子 | 運算逾時、執行緒阻塞、記憶體膨脹 | 延遲極度穩定，無 GC Pause 幹擾 | 啟動 1.35x 剛性幾何阻尼與執行緒限流 |
| **Phase 4: Governance** | 2-Pass ZDR & WORM Guard | 2-Pass 實體抹除 (0xAA → 0x00)、SHA-256 | 敏感資料殘留、側信道竊密、記憶體未清零 | 敏感殘留量 = 0.00 MB，WORM 簽收 | 執行強制實體覆寫並鎖定硬體核心閘門 |
