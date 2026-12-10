# 表一：模具工程防禦矩陣與門禁指標表 (docs/TABLE_01_DEFENSE_MATRIX.md)
> **模組番號**：`PG-MOD-29-MOLD` (MOD_MOLD_ENGINE)  
> **標準規格**：ASIL-D / 拔模斜度 >= 1.5° / 50GB 顯存硬熔斷 / 2-Pass ZDR (0.00MB 殘留)  

| 檢測階段 (Phase) | 監控物理量 / 算子 | 安全裕度標準 (Tolerance) | 致命缺陷模式 (Anti-Pattern) | 門禁守衛標準 (Hard Gate) | 阻尼與自愈動作 (Recovery) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress** | DraftAngleGuard | 拔模斜度 $\ge 1.5^\circ$ | 零拔模角導致脫模拉傷 | 倒勾 (Undercut) 檢測 0 Error | 自動標註滑塊 (Slider) 機構干涉區 |
| **Phase 2: Staging** | ShrinkageCompensator | 縮水率補償公差 $\pm 0.002\text{mm}$ | 塑料冷卻收縮變形未預放 | 尺寸封閉矩陣 100% 完整 | 依材質庫（ABS/PC/PA66）強制套用尺度張量 |
| **Phase 3: Compute** | CoreCavitySplitter | 分型面貼合間隙 $< 0.005\text{mm}$ | 模具咬合毛邊 (Flash) 溢料 | 水壓試驗與 50GB 顯存熔斷 | 啟動 1.35x 剛性曲率平滑阻尼 |
| **Phase 4: Governance** | WORMTransferEngine | 2-Pass ZDR 清零 ($0.00\text{MB}$) | 0KB 空白檔、STEP 實體破裂 | 母庫 SHA-256 Hash 吻合 | 抹除本地快取，簽發 WORM-MOLD 憑據 |
