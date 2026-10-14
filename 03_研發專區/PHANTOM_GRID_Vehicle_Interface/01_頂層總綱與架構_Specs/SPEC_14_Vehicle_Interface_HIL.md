# PHANToM Grid 技術白皮書：vehicle-hil-interface
**模組代號**：PG-MOD-14-HIL  
**架構階層**：04_功能模組庫_Level2_Modules/vehicle_interface/ / 01_頂層總綱與架構_Specs/  
**目標規格**：01_頂層總綱與架構_Specs/SPEC_14_Vehicle_Interface_HIL.md  
**車規等級**：ISO 26262 ASIL-D / ISO 11898-2 / IEEE 802.1AS (gPTP)  

---

### 圖一：系統總體架構與拓撲圖
- 算法主機 (Orin/Thor) ➔ SOME/IP & gPTP ➔ Safety MCU (TC397 雙核鎖步) ➔ CAN-FD ➔ FIU 故障注入 ➔ 線控底盤 (0x120/0x122) ➔ 物理 E-STOP 繼電器 (<10ms 熔斷)。

### 圖二：全生命週期時序互動流向圖
- 10ms 硬實時閉環 ➔ 注入 CAN_H 對地短路 ➔ 差分電壓坍塌產生 Error Frame (TEC > 255) ➔ 觸發 ASIL-D FTTI 硬熔斷 (<50ms) ➔ 繼電器斷電退避機械液壓 ➔ 清除故障 ➔ 128x 11 隱性位元自動恢復 (<100ms)。

### 圖三：動態數值與阻尼狀態轉移圖
- HIL_STANDBY ➔ NOMINAL_REALTIME_FLOW ➔ BUS_DEGRADED (負載>85% / 施加 1.35x 剛性阻尼) ➔ HARDWARE_MELTDOWN (E-STOP 物理熔斷 / ZDR 緩衝覆寫清零 0xAA->0x00) ➔ BUSOFF_RECOVERY。

### 圖四：安全邊界、顯存熔斷與幾何防護隔離圖
- CAN-FD 負載上限 85% / gPTP 偏差 Offset <= 500ns / SOME/IP 延遲 <= 10.0ms / Watchdog 窗口 18ms~22ms / FTTI <= 50ms。

### 表一：系統資源調配、臨界邊界與防禦矩陣表
- Phase 1 Ingress: CAN-FD 負載 > 85% 啟動非關鍵幀截斷；gPTP 偏差 > 500ns 注入 1.25x 阻尼濾波。
- Phase 2 Staging: Watchdog 逾時立即觸發 NMI 中斷；SOME/IP 丟包 > 10^-6 啟動 Zero-Copy 靜態佇列重置。
- Phase 3 Compute: Glass-to-Chassis 硬延遲 > 45ms 施加 1.35x 運動學減速阻尼。
- Phase 4 Governance: 物理短路觸發繼電器 <= 10ms 物理斷電；ZDR 雙重覆寫 (0xAA->0x00) 殘留量校驗 0.00 MB。