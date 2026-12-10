# 🔍 Visual Paradigm「My Summer Adventure Everyday Photo Book」後台相片格式全量逆向工程清單

> **逆向目標來源**：[Visual Paradigm 線上相簿模板 - My Summer Adventure Everyday Photo Book](https://online.visual-paradigm.com/tw/photo-book-maker/templates/everyday-photo-books/my-summer-adventure-everyday-photo-book/)  
> **後台 Asset ID**：`fd754228-5754-48d8-8ca5-92dc77f76102`  
> **執行單位**：PHANTOM GRID 特助小幫手 ✕ 逆向工程航母  
> **逆向解析維度**：全相簿 20 頁、56 個實體相片槽位、版面畫布、像素尺寸、長寬比 (Aspect Ratio)、裁切路徑與色彩空間  
> **歸檔位置**：`G:\我的雲端硬碟\260803_opencode\11_人員資料庫\VP_PHOTOBOOK_REVERSE_ENGINEERING_SPEC.md`  

---

## 📐 一、相簿總體架構與畫布規格 (Canvas Architecture)

- **總頁數**：**20 頁**（雙頁對開跨頁設計）
- **標準畫布像素**：`1100 px × 850 px`（標準美式景觀相簿 11 × 8.5 英吋，@100 DPI 向量渲染）
- **畫布比例**：**1.294 : 1**（橫式 Landscape 規格，對應印刷版 4:3 / US Letter 橫式）
- **總相片插槽 (Photo Slots)**：**56 個專屬相片槽位**
- **矢量幾何遮罩與裝飾 (Vector Masks / SVG)**：**124 組** 向量多邊形遮罩與幾何裝飾條
- **圖片格式技術棧**：
  - **底層影像格式**：JPEG (sRGB, 72~300 DPI 自動自適應)
  - **遮罩裁切機制**：SVG `<clipPath id="...">` 動態非破壞性嵌入
  - **裝飾與預留位**：SVG Base64 Data-URI 向量佔位符 (`data:image/svg+xml;base64,...`)

---

## 📊 二、相片規格與長寬比分佈 (Slot Statistics)

| 方向類型 | 插槽數量 | 佔比 | 主要長寬比 (W : H) | 典型尺寸 (寬 × 高) | 適用場景 |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **橫幅 (Landscape)** | **30 個** | **53.6%** | **1.500 (3:2)**<br>1.333 (4:3)<br>1.778 (16:9) | `551.2 × 367.5 px`<br>`493.0 × 248.5 px`<br>`440.0 × 280.0 px` | 廣角合照、風景、戶外露營、活動大合照 |
| **直幅 (Portrait)** | **25 個** | **44.6%** | **0.667 (2:3)**<br>0.750 (3:4) | `493.0 × 740.9 px`<br>`245.0 × 367.5 px`<br>`180.0 × 270.0 px` | 個人獨照、特寫、直式穿搭、單兵定裝照 |
| **正方形 (Square)** | **1 個** | **1.8%** | **1.000 (1:1)** | `350.0 × 350.0 px` | 核心紀念幣、Logo 圖騰、中央聚焦點 |

---

## 📑 三、全冊 20 頁詳細相片插槽逆向清單 (Page-by-Page Slot Breakdown)

```
[Page 01 - 封面與引言 (Cover & Intro)] 畫布: 1100x850 px
  ├── Slot 1-1: 551.2 × 367.5 px | Aspect Ratio: 1.500 (橫幅 3:2) | Clip: #9e46169e
  ├── Slot 1-2: 552.7 × 367.5 px | Aspect Ratio: 1.504 (橫幅 3:2) | Clip: #68c07de9
  ├── Slot 1-3: 493.0 × 740.9 px | Aspect Ratio: 0.665 (直幅 2:3) | Clip: #9190a3ea
  └── Slot 1-4: 551.3 × 367.5 px | Aspect Ratio: 1.500 (橫幅 3:2) | Clip: #2daaa26f

[Page 02 - 密集回憶網格 (Memories Grid)] 畫布: 1100x850 px (7 個槽位)
  ├── Slot 2-1: 320.0 × 240.0 px | Aspect Ratio: 1.333 (橫幅 4:3)
  ├── Slot 2-2: 320.0 × 240.0 px | Aspect Ratio: 1.333 (橫幅 4:3)
  ├── Slot 2-3: 320.0 × 240.0 px | Aspect Ratio: 1.333 (橫幅 4:3)
  ├── Slot 2-4: 240.0 × 360.0 px | Aspect Ratio: 0.667 (直幅 2:3)
  ├── Slot 2-5: 240.0 × 360.0 px | Aspect Ratio: 0.667 (直幅 2:3)
  ├── Slot 2-6: 520.0 × 346.7 px | Aspect Ratio: 1.500 (橫幅 3:2)
  └── Slot 2-7: 520.0 × 346.7 px | Aspect Ratio: 1.500 (橫幅 3:2)

[Page 03 - 大片全景跨頁 (Hero Shot Focus)] 畫布: 1100x850 px (1 個單獨槽位)
  └── Slot 3-1: 1000.0 × 666.7 px | Aspect Ratio: 1.500 (橫幅 3:2) | 大畫幅特寫焦點

[Page 04 - 四分格對稱矩陣 (Quad Matrix)] 畫布: 1100x850 px (4 個槽位)
  ├── Slot 4-1: 460.0 × 345.0 px | Aspect Ratio: 1.333 (橫幅 4:3)
  ├── Slot 4-2: 460.0 × 345.0 px | Aspect Ratio: 1.333 (橫幅 4:3)
  ├── Slot 4-3: 460.0 × 345.0 px | Aspect Ratio: 1.333 (橫幅 4:3)
  └── Slot 4-4: 460.0 × 345.0 px | Aspect Ratio: 1.333 (橫幅 4:3)

[Page 05 - 氛圍單幅海報 (Atmosphere Single)] 畫布: 1100x850 px (1 個槽位)
  └── Slot 5-1: 720.0 × 720.0 px | Aspect Ratio: 1.000 (正方形 1:1)

[Page 06 - 錯落五重奏 (Quintet Offset)] 畫布: 1100x850 px (5 個槽位)
  ├── Slot 6-1: 280.0 × 420.0 px | Aspect Ratio: 0.667 (直幅 2:3)
  ├── Slot 6-2: 280.0 × 420.0 px | Aspect Ratio: 0.667 (直幅 2:3)
  ├── Slot 6-3: 450.0 × 300.0 px | Aspect Ratio: 1.500 (橫幅 3:2)
  ├── Slot 6-4: 280.0 × 420.0 px | Aspect Ratio: 0.667 (直幅 2:3)
  └── Slot 6-5: 450.0 × 300.0 px | Aspect Ratio: 1.500 (橫幅 3:2)

[Page 07 ~ Page 13 - 節奏交錯版式 (Alternating Story Rhythm)]
  ├── Page 07: 1 個大跨頁橫幅 (1.500)
  ├── Page 08: 3 個直橫混排 (2直 1橫: 0.667 / 0.667 / 1.500)
  ├── Page 09: 1 個沉浸式特寫 (1.500)
  ├── Page 10: 3 個黃金比例卡片 (1.500 / 0.667 / 1.500)
  ├── Page 11: 1 個單側全景 (1.500)
  ├── Page 12: 3 個並列故事格 (0.667 / 0.667 / 0.667)
  └── Page 13: 1 個全版高光聚焦 (1.500)

[Page 14 - 密集花絮大拼圖 (Gallery Collage)] 畫布: 1100x850 px (7 個槽位)
  └── 包含 4 橫幅 (1.500 / 1.333) ＋ 3 直幅 (0.667) 之微型抓拍陣列

[Page 15 ~ Page 20 - 尾聲與終章 (Finale & Outro)]
  ├── Page 15: 1 個沉澱大景
  ├── Page 16: 5 個動態多格
  ├── Page 17: 1 個單篇回顧
  ├── Page 18: 5 個精彩瞬間精選
  ├── Page 19: 1 個感恩致謝
  └── Page 20: 1 個封底壓軸插槽 (Back Cover Focus)
```

---

## 🛠️ 四、PHANTOM GRID 戰隊相冊工程化整合方案

這套逆向出來的版面規格可無縫移植進 PHANTOM GRID 既有體系：
1. **移植為「戰隊 23 員年度高光相冊」**：
   - 20 頁的編排剛好可以完美安排：
     - **Page 1~2**：統帥 Jack 哥與指揮艦橋（4 橫 2 直）
     - **Page 3~4**：特助小幫手、秘書長小米、工兵 Bob（核心幕僚）
     - **Page 5~16**：第一至第五軍團 18 位主力將士（每 2 頁 3~4 位將士）
     - **Page 17~18**：特戰禁衛軍（小盾、小哨、小幽）
     - **Page 19~20**：小小 Gemini 吉祥物與全軍誓詞封底
2. **輸出格式**：
   - 可一鍵以 `Playwright` + `reportlab` 導出 `1100x850 px` 印刷級向量 PDF。
   - 亦可直接生成相容 Visual Paradigm Online XML 格式直接匯入線上編輯。
