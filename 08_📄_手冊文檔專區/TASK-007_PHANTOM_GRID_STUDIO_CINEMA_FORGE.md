# TASK-007: PHANTOM GRID :: STUDIO CINEMA FORGE (0 Token 方案 B 影片全自動流水線)

**任務編號**：`TASK-PG-2026-007`  
**分派對象**：特戰工兵 Bob (C:\ibm-bob\01_WORKSPACE)  
**最高指揮官指導**：「打造出來多是 PHANTOM GRID」與「全部做完」——全世界第一套專屬技術展示與商業路演的 1080P/60FPS 影片自動合成流水線，統一烙印 PHANTOM GRID 品牌與好萊塢級動態焦點！

---

## 1. 任務目標
現有影片製作依賴昂貴的人工剪輯或隨機的雲端 AI 視頻。
工兵 Bob 必須利用 50 Bobcoins 雲端 GPU 算力，將第三辦公室方案 B 影片規範封裝為一套完全零外部依賴、純本地運行的單一獨立 Python CLI 工具：
**`phantom_grid_cinema.py`**（支援別名 `pg-cinema`）及配套單元測試 `test_phantom_grid_cinema.py`。

---

## 2. 核心規格
1. **終端 ASCII 戰袍與品牌烙印**。
2. **三大升級黃金規範實裝**：
   - **文字零重疊動態排版 (No-Overlap Guard)**：採用動態 bounding-box 與雙層解耦排版，杜絕像素碰撞。
   - **科技深藍玻璃擬態全景字幕列**：底部標準字幕框 `[40, 940, 1880, 1050]`，字字清晰。
   - **講到哪指到哪動態焦點追蹤 (Active Pointer Tracking)**：依時間軸毫秒級聯動，動態渲染霓虹高亮框與箭頭 `▶ [ACTIVE: ...]`。
3. **CapCut Bridge 路演工程包直出**：
   - 自動生成分鏡腳本 JSON（`storyboard.json`）、動態英文字幕（`subtitles.srt`）與展示素材包。
4. **子命令支援**：
   - `build`：合成 1080P 方案 B 影片分鏡與幀序列。
   - `storyboard`：生成 CapCut 路演工程 JSON 與 SRT。
   - `info`：反查影片流水線規格與統帥授權指針。

---
**發布節點**：PHANTOM GRID Command HQ ✕ 小米海關  
