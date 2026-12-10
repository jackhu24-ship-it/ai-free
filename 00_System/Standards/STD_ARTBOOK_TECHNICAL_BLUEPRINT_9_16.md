# PHANToM GRID :: 9:16 概念設定集與工業圖鑑技術藍圖規範 (STD-ARTBOOK-BLUEPRINT-9X16)
> **全軍標準代號**：`STD-STYLE-ARTBOOK-BLUEPRINT-9X16`  
> **最高立憲導師**：🎖️ Jack Hu (霸丸哥) 親傳美學骨架與色板  
> **執行官**：👩‍💼 Commander Xiaomi (小米)  
> **畫布標準**：直式海報 `9:16` 比例（基準：`1440 x 2560` QHD Portrait / `2160 x 3840` 4K Portrait）  
> **核心風格**：戰鎚 40K 哥德式重裝工業 ✕ 蒸汽龐克（Warhammer 40k Gothic Industrial x Steampunk）

---

## 🏛️ 一、 六大功能區塊精確骨架座標系統 (9:16 Master Grid Skeleton)

基準畫布解析度：**`1440 x 2560`**（直式 9:16 像素座標系）：

```
+-------------------------------------------------------------------------+
| [A. 頂部陣營標題區 Header / Banner] (Y: 60 - 225, 佔比 ~7%)              |
| 陣營紋章 (70,70)-(160,160) | 主標題 (FORGE) | 副標題 | 世界觀信條宣言     |
+-----------------------------------+-------------------------------------+
| [B. 規格與戰力指標區] (佔比 ~17%)   | [C. 中央 3/4 立體主視覺區 Hero Render] |
| (X: 70~560, Y: 250~680)           | (X: 580~1370, Y: 250~1500, 佔比 50%)|
| • 型號: BASTION-CLASS             |                                     |
| • 艦種: FORGE BATTLESHIP          | • 45 度角前側立體戰艦完整造型       |
| • 尺寸: 1,245.0 METERS            | • 艦首撞角、蒸汽煙囪、主砲塔特寫    |
| • 能力長條圖: 火力/裝甲/機動/射程 | • 暗鐵裝甲 ✕ 黃銅青銅鑲邊 ✕ 熔爐橘火  |
| • 評級標註: S / A+ / B / A        |                                     |
|                                   |                                     |
+-----------------------------------+-------------------------------------+
| [D. 正交三視圖區 Orthographic Views]| [E. 右側局部特寫區 Detail Insets]    |
| (X: 70~820, Y: 1530~2180, 佔比 25%)| (X: 840~1370, Y: 1530~2180)        |
| • 側視圖 (SIDE ELEVATION VIEW)    | • 01: 陣營徽章與教條 (COVENANT)     |
| • 俯視圖 (TOP PLAN VIEW)          | • 02: 艦首撞角與裝甲 (PROW DETAIL)  |
| • 全長尺寸標註線 (< 1,245 m >)    | • 03: 推進引擎特寫 (ENGINE DETAIL)  |
+-----------------------------------+-------------------------------------+
| [F. 底部關鍵模組展示長條 Component Strip] (Y: 2200 - 2480, 佔比 ~11%)    |
| 均分 4 欄: [1. 攻城砲] | [2. 鍋爐煙囪] | [3. 製造艙] | [4. 活塞砲塔]      |
+-------------------------------------------------------------------------+
```

---

## 🎨 二、 哥德工業 ✕ 蒸汽龐克權威色板 (Sovereign Color Palette)

| 色彩角色 | 色彩名稱 | 十六進位 (HEX) | RGB 數值 | 應用場景與物理語意 |
| :--- | :--- | :--- | :--- | :--- |
| **圖紙基底** | Blueprint Off-White | `#EBEEF2` | `(235, 238, 242)` | 淺灰白技術製圖圖紙底色，柔和護眼、專業藍圖質感。 |
| **主輔助網格**| Technical Drafting Grid| `#D7DCE4` | `(215, 220, 228)` | 40px/200px 極細工程網格、十字準星、圓規刻度線。 |
| **裝甲深鐵** | Gothic Iron Ore | `#1C1F26` | `(28, 31, 38)` | 戰鎚哥德式重裝甲、艦體外殼、標題主文字。 |
| **復古黃銅** | Steampunk Brass | `#C5A059` | `(197, 160, 89)` | 蒸汽龐克黃銅鑲邊、管線接頭、裝飾雕花、主要標線。 |
| **高階青銅** | Imperial Bronze | `#8C6D37` | `(140, 109, 55)` | 銘牌外框、次級分界線、機構鉚釘。 |
| **熔爐烈火** | Furnace Core Orange | `#FF6D00` | `(255, 109, 0)` | 鍋爐通風口、蒸汽等離子散熱孔、內部熾熱熔光。 |
| **警戒猩紅** | Covenant Crimson | `#B42828` | `(180, 40, 40)` | 陣營徽章背景、S 級戰力指標進度條、尺寸標註線。 |
| **深空藍鋼** | Deep Naval Slate | `#232D3C` | `(35, 45, 60)` | 規格看板抬頭、正交圖視窗底色、模組卡片標籤。 |

---

## 🔍 三、 徹底消滅 AI 拼寫亂碼的「純工程字型與天卷修復字典」

AI 生圖（如 Midjourney / SD）常見之變形亂碼，在 PHANToM GRID 規格中強制替換為標準世界觀工業名詞：

| AI 繪圖變形亂碼 (Anti-Pattern) | PHANToM GRID 正式工程名詞 (Corrected) | 物理與設計定義 |
| :--- | :--- | :--- |
| `ENBLEM` / `EMBLM` | **`EMBLEM` / `COVENANT EMBLEM`** | 陣營紋章（紅底金齒輪與戰鎚） |
| `DEFALL` / `DETALL` | **`DETAIL` / `PROW DETAIL`** | 艦首裝甲與撞角工程特寫 |
| `LEVGTH` / `LENTH` | **`LENGTH` / `OVERALL LENGTH: 1,245.0 m`** | 艦體總長標註尺寸線 |
| `PESTON` / `PISTONN` | **`PISTON` / `PISTON TURRET`** | 液壓活塞驅動之近防重型砲塔 |
| `BARTION` / `BASTN` | **`BASTION-CLASS`** | 堡壘級重裝戰艦代號 |
| 亂碼拉丁字母 | **`STEEL UNITES WORLDS`** | 陣營核心信條世界觀標語 |

---

## 🚀 四、 提示詞公式 (Prompt Formula for Concept Art Sheet)

若需以 AI 工具（如 Midjourney v6 / Flux）生成底圖素材，標準提示詞母版：

```text
concept art sheet, infographic layout, technical blueprint background, 
[BASTION-CLASS FORGE BATTLESHIP], 
steampunk gothic industrial warship, dark iron and brass armor plating, glowing orange furnace vents, 
3/4 hero perspective angle in center, 
top left stat bars with red progress indicators and letter grades, 
left bottom orthographic blueprint with clean side view and top view with dimensional line annotation, 
right side detail callout boxes showing prow ram and plasma engine, 
bottom horizontal component strip with four modular inset boxes, 
clean off-white grid background, subtle drafting lines, precision technical crosshairs, architectural artbook page, 
8k resolution, cinematic lighting, masterpiece --ar 9:16 --v 6.1 --style raw
```

---

## 💻 五、 實體渲染產物存證

- **實體 1440x2560 骨架圖檔**：`00_Command_HQ/STD_ARTBOOK_TECHNICAL_BLUEPRINT_9_16.png`
- **解析度**：`1440 x 2560`（9:16 純向量高精圖紙）
- **母庫雙向同步**：`G:\我的雲端硬碟\260803_opencode\00_System\Standards\STD_ARTBOOK_TECHNICAL_BLUEPRINT_9_16.md`
