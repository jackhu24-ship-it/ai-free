# 表一：系統資源調配、臨界邊界與防禦矩陣表 (Defense Matrix :: PG-MOD-17-COSMOS)

| 關鍵安全指標 (Key Metric) | 標稱標準 (Nominal) | 警報臨界點 (Warning) | 硬熔斷紅線 (Hard E-STOP) | 防禦阻尼 / 熔斷機制 (Defense SOP) | ASIL 等級 |
| :--- | :---: | :---: | :---: | :--- | :---: |
| **全域顯存佔用 (VRAM)** | <= 28.0 GB | 45.0 GB | >= 50.0 GB | 立即觸發 HARD_MELTDOWN 抱閘急停 | ASIL-D |
| **物理守恆漂移容差 (Drift)** | <= 0.05 (嚴格守恆) | 0.08 (幾何擾動) | > 0.15 (非物理幻覺) | 切換 1.35x 剛性幾何阻尼 / 阻斷非法軌跡 | ASIL-D |
| **SRAM 物理微內核延遲** | <= 1.85 us | 3.50 us | > 10.0 us | 換頁阻斷，強制回退靜態快取分配 | ASIL-D |
| **跨構型對齊維度 (OSCAR)** | 7~32 DoF | 48 DoF | > 64 DoF | 拒絕非標具身拓撲，切換降級流形空間 | ASIL-B |
| **自對弈閉環頻率 (Loop)** | 60 FPS (16.66 ms) | 45 FPS (22.2 ms) | < 30 FPS | 自動啟用 1.35x 平滑補償與物理狀態重置 | ASIL-B |
| **記憶體殘留清理 (ZDR)** | 0.000000 MB | > 0.0001 MB | 任何弱引用未置零 | 2-Pass (0xAA -> 0x00) 雙重物理覆寫 | ASIL-D |
| **WORM 存證防重放 (Nonce)** | 嚴格單調遞增 | 重複 Nonce 請求 | 雜湊值碰撞衝突 | 重放攻擊即刻攔截拋出 SecurityError | ASIL-D |
