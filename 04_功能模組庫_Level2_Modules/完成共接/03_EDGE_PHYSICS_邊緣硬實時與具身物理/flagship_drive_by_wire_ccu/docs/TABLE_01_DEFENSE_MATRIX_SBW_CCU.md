# TABLE_01_DEFENSE_MATRIX_SBW_CCU.md
## 車規級線控底盤控制器 (SBW-CCU) 全階段防禦矩陣表

| 執行階段 (Phase) | 核心硬體/軟體算子 | 資源與參數配置 | 致命故障模式 (Failure Mode) | 門禁標準 (Hard Gate) | 阻尼與自癒機制 (Damping / Recovery) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress** | 雙軌 CAN-FD 64B & ADC 採樣 | 5,000 fps 吞吐、IEEE 802.1AS 鎖相 | 總線干擾、Bus-Off 丟包、幀抖動 | 丟包率 = 0.000%，延遲 $\le 1.85\,\mu\text{s}$ | 50ms 硬體看門狗重置，自動切入安全備援信道 |
| **Phase 2: Staging** | 電源拓撲與 BMS 壓降箝位 | 48V 主電網 + 12V 輔助、超電容緩衝 | 轉向電機瞬間啟動拉塌電壓 ($>0.5\text{V}$) | 匯流排電壓跌落 $\le 0.50\,\text{V}$ | 毫秒級主動式 MOSFET 理想二極體旁路補償 |
| **Phase 3: Compute** | no_std Rust FOC 向量驅動 | 20kHz SVPWM、Clark/Park 變換 | 電流過衝、磁飽和、125Hz 結構共振 | 響應延遲 $\le 1.85\,\mu\text{s}$，125Hz 陷波 -32dB | 1.35x 剛性幾何阻尼保護，限制最大轉矩斜率 |
| **Phase 4: Governance**| SRAM PUF & 2-Pass ZDR 物理自毀 | 國防級金鑰加密、開箱觸發保護 | 物理探針竊密、逆向工程、內存殘留 | 敏感金鑰 0.00MB 殘留，擦除延遲 $< 1\,\mu\text{s}$ | 2-Pass (0xAA -> 0x00) 雙重物理覆寫銷毀 |
