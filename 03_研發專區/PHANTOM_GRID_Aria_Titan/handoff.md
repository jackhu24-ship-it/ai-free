# PHANToM Grid - Project Handover State (SSOT)

## 系統版本與里程碑
- **當前版本**: v1.0.0-phantom-nexus
- **最新 Git Commit**: fd427e0
- **Release Tag**: v1.0.0-phantom-nexus
- **驗收狀態**: 全模組 12 位一體 + 中央總裝編排器 (Milestone 259 ~ 271) 全部驗收通過 (PRODUCTION READY)

## 模組全景與閉環規格 (Spec-First)
1. **PG-MOD-01-ANC**: SPEC_01 4D 時空幾何約束與錨定模組
2. **PG-MOD-02-NAR**: SPEC_02 神經外觀渲染器 (Triton SRAM Kernel)
3. **PG-MOD-03-MPS**: SPEC_03 多卡管線排程器 (NCCL 雙流重疊)
4. **PG-MOD-04-PHY**: SPEC_04 動態物理 Critic (剛性阻尼狀態機)
5. **PG-MOD-05-MCP**: SPEC_05 具身 MCP 連接器 (40+ Tools 協議)
6. **PG-MOD-06-EDG**: SPEC_06 邊緣感知資料流 (LiDAR/點雲零拷貝穿透)
7. **PG-MOD-07-SWM**: SPEC_07 異質叢集共識引擎 (拜占庭容錯 / 狀態對齊)
8. **PG-MOD-08-VLT**: SPEC_08 PPM 冗餘保險庫 (不可逆 ROM 重生 / 快照復原)
9. **PG-MOD-09-VIS**: SPEC_09 提詞視覺化 (60 FPS 3D 時空投影 / 排印天條)
10. **PG-MOD-10-ORCH**: SPEC_10 全系統動態調度器 (微內核無鎖 IPC / 毒丸熔斷)
11. **PG-MOD-11-DIST**: SPEC_11 分散式時鐘同步器 (PTP 亞微秒 / Raft 共識 / 腦裂隔離)
12. **PG-MOD-12-EDGE**: SPEC_12 邊緣自適應具身控制器 (1kHz 伺服閉環 / 奇異點 DLS / ASIL-D E-STOP)
13. **PG-NEXUS-CORE**: SPEC_13 中央總裝編排大腦 (12 模組全管線貫通 / 32MB ZDR 物理覆寫)

## 核心安全防禦矩陣
- **ASIL-D 邊界防禦**: 關節過載 (>85Nm)、時鐘失步 (>2000ns)、排程逾時 (>20ms) 硬體硬熔斷。
- **ZDR (Zero-Data-Retention)**: 物理記憶體雙重覆寫 (0xAA -> 0x00)，殘留量校驗 0 bytes。
