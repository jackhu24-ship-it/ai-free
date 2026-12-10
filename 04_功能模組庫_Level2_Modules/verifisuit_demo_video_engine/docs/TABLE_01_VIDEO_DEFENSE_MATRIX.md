# PHANToM Grid :: TABLE_01_VIDEO_DEFENSE_MATRIX v2.0-SS

## 全階段影片製作與防禦矩陣表 (表一)

| 製作階段 (Phase) | 節點名稱 | 核心參數與製作工藝 | 臨界痛點 / 風險邊界 | 防禦機制與驗收門禁 (Pass Gate) |
| :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress** | 敘事腳本與音軌定錨 (AudioAnchor) | 總長 03:05（185 秒），切分為 7 幕；旁白正規化 -14 LUFS，語速 155–165 WPM | 開場鋪陳過長導致前 30 秒流失；音量波動 | 前 25 秒完成痛點破題＋AWS 技術棧亮牌；峰值 ≤−1.0 dBTP |
| **Phase 2: Staging** | 板塊與色票配置 (LayoutBinder) | 採用 85% #F8FAFC 雲白底＋#2563EB 鈷藍＋#10B981 翡翠綠；跨平台切換採 65% / 35% 雙欄 | 網頁跳轉 WhatsApp 畫面割裂；白底配淺灰字對比不足 | WCAG 2.2 對比度強制 ≥4.5:1；雙欄聯動零黑屏跳切 |
| **Phase 3: Compute** | 局部聚光與運鏡驅動 (SpotlightDriver) | 轉場 0.45s（Cubic-Bezier）；點擊按鈕出現波紋；鑑識 Metadata 區 1.35x 放大 | 控制台文字在 7 吋/手機螢幕糊成一團；畫面靜止過久 | 每 3–5 秒一次游標推進或彈窗聚焦；細節面板強制放大 ≥1.35× |
| **Phase 4: Governance** | 《文書天卷》安全框與輸出 (SafeExporter) | 鎖定 80% Title Safe（四邊內縮 10%）；輸出 1920x1080 60FPS 與 cover_image.png | 底部字幕遭播放器進度條遮擋；封面圖比例不符 | 主標 ≥40pt、內文 ≥18pt、字幕置於 82%–88% 高度；簽發 WORM 收執 |