# PHANToM Grid :: Forge Concept Blueprint Master Layout Specification
> **文件版本**：`v1.0.0-FORGE-SPEC`  
> **畫布標準**：直式海報圖鑑 9:16（標準 1440 × 2560 px / 1080 × 1920 px）及 16:9 橫式簡報對照  
> **設計風格**：哥德式重工業軍事檔案（Warhammer 40K Gothic Industrial + Steampunk Technical Blueprint）

---

## 🏛️ 一、 9:16 直式畫布整體網格座標與分區佔比 (1440 × 2560 px)

全版面劃分為五大核心功能區域，邊界嚴守安全留白（Margin: 48px），嚴禁任何文字撞框破框：

```
+-------------------------------------------------------------------------+
| [Zone 1: Header & World Banner] (0% ~ 9.0% / Y: 48 ~ 230px)             |
|   Left: Covenant Badge  |  Center: "FORGE" Hero Title  |  Motto & Lore  |
+-----------------------------------+-------------------------------------+
| [Zone 2: Stats & Identification]  | [Zone 3: Central Hero 3/4 Render]   |
| (9.0% ~ 48.0% / Y: 240 ~ 1230px)  | (9.0% ~ 56.0% / Y: 240 ~ 1435px)    |
|   • Model & Vehicle Class Badge   |   • 3/4 Isometric Perspective Render|
|   • 4-Metric Rating Bars (S/A/B)  |   • Prow Ram & Dorsal Boiler Smoke  |
|   • Technical Dimension Labels    |   • Industrial Fortress Silhouette  |
+-----------------------------------+-------------------------------------+
| [Zone 4: Orthographic Views]      | [Zone 5: Detail Insets & Lore]      |
| (48.0% ~ 78.0% / Y: 1240 ~ 1995px)| (56.0% ~ 78.0% / Y: 1445 ~ 1995px)  |
|   • Top Orthographic View         |   • Covenant Emblem Callout Box     |
|   • Side Orthographic View        |   • Prow Ram Armor Plating Detail   |
|   • CAD Dimension Line (1,245 m)  |   • Engine & Reactor Core Detail    |
+-----------------------------------+-------------------------------------+
| [Zone 6: Bottom Component Strip] (78.0% ~ 96.0% / Y: 2010 ~ 2460px)     |
|   [ 01 Siege Cannon ] [ 02 Boiler Stack ] [ 03 Hangar Bay ] [ 04 Turret]|
+-------------------------------------------------------------------------+
| [Footer & Clearance Stamp] (96.0% ~ 100.0% / Y: 2470 ~ 2512px)          |
|   CLASSIFIED MILITARY RECORD // PHANTOM GRID PROTOCOL // 0.00MB RESIDUAL|
+-------------------------------------------------------------------------+
```

---

## 📐 二、 精確座標矩陣表 (Coordinate Matrix at 1440 × 2560 px)

| 分區代號 | 區域名稱 | X 軸起點 (px) | Y 軸起點 (px) | 寬度 W (px) | 高度 H (px) | 核心包含元素 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Zone 1** | 頂部標題與徽章橫幅 | 48 | 48 | 1344 | 180 | 陣營紅底金印徽章、`FORGE` 64px 標題、`STEEL UNITES WORLDS`、背景工業堡壘剪影 |
| **Zone 2** | 左上角型號與戰力面板 | 48 | 240 | 480 | 980 | `BASTION-CLASS`、`FORGE BATTLESHIP`、火力/防禦/機動/射程四階紅金進度條與 S/A 級別章 |
| **Zone 3** | 中央立體 3/4 主視覺區 | 420 | 240 | 972 | 1190 | 前側 45 度角戰艦本體、撞角特寫、煙囪熔爐微光、大氣熱失真與幾何投影 |
| **Zone 4** | 左下角正交工程視圖區 | 48 | 1240 | 720 | 750 | 俯視圖 (TOP VIEW)、側視圖 (SIDE VIEW)、高精向量箭頭標註線（全長 1,245 m）、比例尺 |
| **Zone 5** | 右下角局部特寫框組 | 792 | 1445 | 600 | 550 | 陣營章放大特寫、艦首撞角裝甲結構（PROW DETAIL）、重力引擎推進艙（ENGINE DETAIL） |
| **Zone 6** | 底部四連裝結構總覽條 | 48 | 2010 | 1344 | 450 | 四欄等寬方框（每框 318 × 450 px，間距 24 px）：攻城主砲、鍋爐煙囪、機庫甲板、活塞副砲塔 |
| **Zone 7** | 底部軍規防偽與審計列 | 48 | 2480 | 1344 | 40 | 軍工認證印戳、防偽雷達準星刻度、WORM 審計流水號、零殘留 (0.00MB) 標籤 |

---

## 🎨 三、 視覺防禦硬門禁 (Visual Hard Gates)

1. **60-20-15-5 色彩分佈剛性守則**：
   - 60% 羊皮白底紋（`#EBEEF2`）搭配細微 0.5px 藍圖格線（`#D8DEE6`）。
   - 20% 槍鐵灰文字、線框與結構骨架（`#1C1F26`）。
   - 15% 黃銅金收邊、徽章飾線與特寫標籤（`#C5A059`）。
   - 5% 熔爐熾橘 / 帝國鮮紅發光與 S 級印章（`#FF6D00` / `#B42828`）。
2. **文字防破框安全隔離帶**：
   - 所有卡片內文字距離框線四周必須保留 $\ge 16\text{px}$ 呼吸安全淨空。
   - 單行文字寬度 $\le \text{Card Width} - 32\text{px}$，超長強制換行或縮級。
3. **無損向量指針天條 (Anti-Mojibake Pointer)**：
   - 嚴禁使用裸 Unicode 箭頭符號（如 `▶`, `▲`）。所有尺寸線箭頭、指針均以向量幾何坐標繪製（`draw_vector_pointer`）。
4. **AI 錯字消除與微字審計**：
   - 針對 AI 生圖易出現的字元變形（如 `DEFALL`, `PESTON`, `LEVGTH`），在生圖提示詞中鎖定「無隨機生成文字 (no pseudo-text)」，並由後製層覆蓋高精向量 Typography。
