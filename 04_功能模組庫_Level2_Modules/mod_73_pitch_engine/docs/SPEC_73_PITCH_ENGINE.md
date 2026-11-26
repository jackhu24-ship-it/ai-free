# PHANToM Grid - MOD_73_PITCH_ENGINE 規格白皮書
> 模組代號：`MOD_73_PITCH_ENGINE`  
> 全稱：PHANToM Grid Autonomous Pitch Synthesis & Teleprompter Orchestrator  
> 安全等級：ASIL-D 演說時序與內容熔斷保障

---

## 一、架構概述
專門將商業提案（Pitch）、提詞腳本與簡報大綱工程化：
1. **輸入**：專案名稱、痛點定義、目標客群、商業模式、Live Demo 路徑、架構規格。
2. **輸出**：嚴格按秒計時的提詞腳本（Teleprompter Script）、標準 8~10 頁 Slide 結構樹、評審 Q&A 預防性防衛矩陣。
3. **熔斷保護**：超過 240 秒時限自動觸發 1.35x 句式阻尼壓縮與末段自動剪裁。

---

## 二、四圖一表規範
- 圖一：系統總體拓撲（見 `diagrams/01_system_topology.mmd`）
- 圖二：Pitch 演說時序控制流（見 `diagrams/02_lifecycle_sequence.mmd`）
- 圖三：演說狀態與提詞進度移轉（見 `diagrams/03_state_transition.mmd`）
- 圖四：時間溢出與內容硬熔斷（見 `diagrams/04_safety_boundaries.mmd`）
- 表一：Pitch 逾時與攻防防禦矩陣表（見 `docs/TABLE_01_DEFENSE_MATRIX.md`）
