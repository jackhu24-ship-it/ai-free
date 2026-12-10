# PHANToM Grid: 4D 神經幾何防禦與動態顯存熔斷系統技術白皮書
**版本**: 1.0.0-PROD  
**體系**: PHANToM Grid Neural Geometric Defense Core  
**驗收狀態**: 全模組 Phase 1 ~ 4 通過 / ZDR 零殘留 / SHA-256 存證完畢  

---

## 一、系統架構總覽 (四圖一表)

### 1.1 圖一：系統總體架構與拓撲圖
- 外部生成採樣迴圈 (FlowMatch / Wan2.1) -> FlowMatchSamplerSchedulerHook
- FlowMatchSamplerSchedulerHook -> DiTGeometricGuidanceAdapter (幾何引導轉接器)
- 統一防禦引擎 (PhantomDefenseEngine SDK):
  1. VRAMGuardDynamicScheduler (50GB 熔斷守門 / 35GB 自適應分塊)
  2. SpatiotemporalAnchor4D (4D 時空特徵幾何錨定)
  3. GeodesicCurvatureEstimator (二階測地曲率平滑器)
  4. EpipolarConsistencyCritic (跨視角本質矩陣 Critic)
- Phase 4 治理審計層: ZDRAuditManager (中介張量 zero_() 物理清零 + SHA-256 日誌)

### 1.2 表一：防禦矩陣表
- VRAMGuard: <35GB 直通, 35~50GB 自適應 Chunk=2, >=50GB 熔斷拋出 MemoryBackoffReject
- 幾何阻尼: 殘差 > 0.08 啟用 1.35x 剛性收縮阻尼
- ZDR 物理銷毀: 中介暫存 zero_() 清零 (Max Abs = 0.0)
- 審計簽名: SHA-256 64-hex 指紋存證於 logs/audit/

8. **模組七：片上 SRAM 融合同步算子**
   - 原始碼：\src/engine/kernels/fused_spatiotemporal.py   - 驗收測試：\	ests/test_fused_spatiotemporal.py9. **模組八：多卡異步雙流 NCCL 通訊排程器**
   - 原始碼：\src/pipelines/multi_gpu_dual_stream_scheduler.py   - 驗收測試：\	ests/test_multi_gpu_dual_stream_scheduler.py
10. **模組九：視訊逆向幾何規格提取器**
   - 原始碼：src/engine/video_reverse_extractor.py
   - 驗收測試：	ests/test_video_reverse_extractor.py

11. **模組十：全生命週期即時可視化監控大盤**
   - 原始碼：src/engine/orchestrator_dashboard.py
   - 驗收測試：tests/test_orchestrator_dashboard.py

12. **模組十一：指揮所 ↔ Gemini 核心大腦雙向共接通訊橋 (Brain Bridge)**
   - 原始碼：scripts/brain_bridge.py
   - 驗收測試：tests/test_brain_bridge.py
   - 架構文檔：docs/GEMINI_BRAIN_LOCAL_OFFICES_ARCHITECTURE.md
