# PHANToM Grid :: Design Skeletons & Visual System (00_DESIGN_SKELETONS)
> **全軍設計體系版本**：`v5.0.0-SOVEREIGN-PENTA-THEME-SYSTEM`  
> **最高立憲原則**：五套視覺主題全要素封裝、視覺與內容解耦、參數化 Design Tokens、13 頁母片總庫一鍵套用、四段式高轉換漏斗閉環、統帥休整第一 (Zero Burden)。

---

## 🏛️ 一、 設計體系總綱與五大旗艦主題矩陣 (Penta-Theme Sovereign Matrix)

本資料夾為 PHANToM Grid 跨專案、跨賽事與多模態資產之**「全域設計系統與模板骨架總庫（Design System & Skeleton Master Repository）」**。  
涵蓋白晝工程藍圖、深空實戰、聖殿旗艦發布、生態綠能穹頂到最終品牌揭曉 CTA 的全鏈路視覺閉環：

| 序號 | 骨架代號 | 視覺基調 | 核心色彩比例 (Distribution) | 字體與排版核心 | 核心適用場景 |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **01** | **`01_FORGE_BLUEPRINT`** | **☀️ 工程藍圖灰橘 (Light Mode)** | **60-20-15-5**<br>60% 羊皮白 (`#F4F3EF`) / 20% 槍鐵灰 (`#1F2428`) / 15% 帝國黃銅 (`#B45309`) / 5% 熔爐熾橘 (`#EA580C`) | 古典羅馬碑銘襯線 (Cinzel)<br>幾何無襯線 (DIN 1451)<br>CAD 等寬 (JetBrains Mono) | 技術架構白皮書、硬體規格書、工程研發報告、CAD 圖紙排版 |
| **02** | **`02_CRIMSON_VOID`** | **🌙 深空血紅黑金 (Dark Mode)** | **55-25-15-5**<br>55% 虛無黑 (`#0B0E14`) / 25% 帝國血紅 (`#8B1E24`) / 15% 聖殿金 (`#C89D54`) / 5% 離子藍白 (`#A5F3FC`) | 圓潤幾何無襯線粗體<br>6~8px 純黑外描邊 + 投影<br>下 1/3 安全避障區 | 痛點突破、紅隊演練、高張力競品攻防簡報、短影音爆款吸睛開局 |
| **03** | **`03_AURELIAN_FLEET`** | **👑 聖殿白金海軍藍 (Flagship)** | **50-25-20-5**<br>50% 陶瓷白 (`#F8FAFC`) / 25% 皇家金 (`#D97706`) / 20% 海軍藍 (`#0F172A`) / 5% 反物質藍 (`#38BDF8`) | 皇室巴洛克碑銘襯線<br>10 大高潮讚嘆句型庫<br>正面中軸莊嚴對稱 ✕ 晨曦逆光 | 年度旗艦產品發布、核心技術壁壘展示、頂級跨國機構合作提案 |
| **04** | **`04_SYLVAN_BIOSPHERE`** | **🌿 生態穹頂白綠金 (Bio-Tech)** | **50-25-20-5**<br>50% 象牙白 (`#FAF8F5`) / 25% 祖母綠 (`#0F766E`) / 20% 香檳金 (`#B48A4E`) / 5% 螢光翠綠 (`#10B981`) | Cormorant Garamond 襯線<br>Montserrat 幾何副標<br>生物遙測數據等寬 | 永續能源、碳中和倡議、生醫健康、生態系統循環與綠色金融 |
| **05** | **`05_OBSIDIAN_PLASMA`** | **💎 黑曜金電漿版 (Luxury CTA)** | **55-25-15-5**<br>55% 黑曜石 (`#111318`) / 25% 香檳金 (`#C5A059`) / 15% 碳灰 (`#2A2F3A`) / 5% 裂隙電漿藍 (`#60A5FA`) | 三行置中品牌字幕<br>四段式高轉換漏斗閉環<br>前下方仰角迫近透視 | 頂級品牌揭曉亮相、高階商業合作提案、短影音最終行動呼籲 (CTA) |

---

## 📁 二、 全庫標準化目錄結構樹 (00_DESIGN_SKELETONS)

```plaintext
00_DESIGN_SKELETONS/
├── tokens/
│   ├── palette.json                  # 五套戰艦主題色彩變數庫 (01 ~ 05，v2.0.0)
│   └── typography.json               # 雙軌字體與短影音字幕規範
│
├── slides/
│   ├── forge_concept_sheet_template.pptx  # 五合一簡報母片總庫 (13 頁完整版)
│   └── generate_master_13_deck.py    # 13 頁母片自動生成與維護腳本
│
├── scripts/
│   └── short_form_4step_hook.md      # 四段式短影音高轉換腳本閉環範本
│
├── 01_FORGE_CONCEPT_BLUEPRINT/       # ☀️ 日間工程藍圖骨架 (Warhammer 40K Gothic Steampunk)
│   ├── tokens/ (palette.json, typography.json, TYPOGRAPHY_GUIDE.md, palette_swatch.png)
│   ├── layouts/ (master_slide_spec.md, forge_template.pptx)
│   ├── prompts/ (concept_sheet_prompt.txt, worldbuilding_lore_copy.md)
│   └── assets/ (blueprint_grid_bg.png, STD_ARTBOOK_TECHNICAL_BLUEPRINT_9_16.png)
│
├── 02_CRIMSON_VOID_CINEMATIC/        # 🌙 夜間深空實戰短影音骨架 (Crimson Dreadnought x Shorts)
│   ├── tokens/ (palette.json, typography.json, palette_swatch.png)
│   ├── layouts/ (short_video_safe_zone_spec.md, crimson_void_template.pptx)
│   ├── prompts/ (crimson_void_prompt.txt)
│   └── assets/ (crimson_void_reference.jpg)
│
├── 03_AURELIAN_FLEET/                # 👑 聖殿白金無畏旗艦骨架 (Aurelian Flagship x Hype Hooks)
│   ├── tokens/ (palette.json, typography.json, palette_swatch.png)
│   ├── layouts/ (heavy_flagship_spec.md, aurelian_template.pptx)
│   ├── prompts/ (aurelian_fleet_prompt.txt, hype_hook_script_templates.md)
│   └── assets/ (aurelian_flagship_reference.jpg)
│
├── 04_SYLVAN_BIOSPHERE/              # 🌿 生態穹頂白綠金骨架 (Bio-Tech / Organic Architecture)
│   ├── tokens/ (palette.json, typography.json, palette_swatch.png, generate_palette_swatch.py)
│   ├── layouts/ (biosphere_dome_spec.md)
│   └── prompts/ (sylvan_biosphere_prompt.txt)
│
├── 05_OBSIDIAN_PLASMA/               # 💎 黑曜金科技與品牌揭曉 CTA 骨架 (Obsidian Plasma x CTA Funnel)
│   ├── tokens/ (palette.json, typography.json, palette_swatch.png, generate_palette_swatch.py)
│   ├── layouts/ (cta_brand_reveal_spec.md, obsidian_plasma_template.pptx)
│   ├── prompts/ (obsidian_plasma_prompt.txt, four_stage_conversion_script_funnel.md)
│   └── assets/ (obsidian_dreadnought_reference.jpg)
│
└── README.md                         # 模板適用場景與呼叫索引 (本文件)
```

---

## 📈 三、 短影音四段式高轉換腳本閉環 (4-Stage Funnel)

1. **探索誘因 (Curiosity Hook, 0~2.5s)**：`Scan new sectors, grab resources`（02_CRIMSON_VOID）
2. **規模鋪陳 (Scale Escalation, 2.5~5.5s)**：`...massive space battles everywhere`（白金巡洋艦隊）
3. **情緒高點 (Peak Awe, 5.5~8.5s)**：`This thing looks absolutely unstoppable`（03_AURELIAN_FLEET）
4. **品牌揭曉 CTA (Brand Reveal, 8.5~12s)**：`That's the reason I got hooked on [BRAND_NAME]`（05_OBSIDIAN_PLASMA）

---

## 💼 五、 兩大實戰特化簡報色板系統 (Specialized Production Decks)

### 1. 商業 12 頁簡報系統 (`commercial_12_template.pptx`)
- **核心定位**：高信任感、明暗節奏分明（75% 亮色主基底 ✕ 25% 深色尊榮轉折與封底）。
- **色盤設定**：[`tokens/commercial_12_palette.json`](file:///C:/Users/user/.gemini/antigravity/worktrees/260803_opencode/lets_get_started/00_DESIGN_SKELETONS/tokens/commercial_12_palette.json)
- **實體母片**：[`slides/commercial_12_template.pptx`](file:///C:/Users/user/.gemini/antigravity/worktrees/260803_opencode/lets_get_started/00_DESIGN_SKELETONS/slides/commercial_12_template.pptx)
- **色板看板**：[`tokens/commercial_12_swatch.png`](file:///C:/Users/user/.gemini/antigravity/worktrees/260803_opencode/lets_get_started/00_DESIGN_SKELETONS/tokens/commercial_12_swatch.png)
- **逐頁節奏**：
  - P01 Cover (Dark #111318) ➔ P02 Pain (#F4F3EF) ➔ P03 Sol (#F8FAFC) ➔ P04 Feat (#F8FAFC) ➔ P05 Arch (#F4F3EF) ➔ P06 Demo (#F8FAFC) ➔ P07 Turning Point (#111318 Peak Awe) ➔ P08 Price (#F8FAFC) ➔ P09 TAM (#FAF8F5) ➔ P10 Comp (#F4F3EF) ➔ P11 Team (#F8FAFC) ➔ P12 Outro & CTA (Dark #111318).

### 2. 黑方 10 頁黑客松系統 (`hackathon_10_template.pptx`)
- **核心定位**：極客硬核、高張力攻防、賽博軍事終端感（100% 全暗黑高對比 Full Dark-Ops Mode）。
- **色盤設定**：[`tokens/hackathon_10_palette.json`](file:///C:/Users/user/.gemini/antigravity/worktrees/260803_opencode/lets_get_started/00_DESIGN_SKELETONS/tokens/hackathon_10_palette.json)
- **實體母片**：[`slides/hackathon_10_template.pptx`](file:///C:/Users/user/.gemini/antigravity/worktrees/260803_opencode/lets_get_started/00_DESIGN_SKELETONS/slides/hackathon_10_template.pptx)
- **色板看板**：[`tokens/hackathon_10_swatch.png`](file:///C:/Users/user/.gemini/antigravity/worktrees/260803_opencode/lets_get_started/00_DESIGN_SKELETONS/tokens/hackathon_10_swatch.png)
- **三態功能高亮**：
  - 痛點/紅隊警報：`#DC2626` (Red-Team Alert)
  - 跑分/吞吐量：`#EA580C` (Telemetry S-Bar)
  - 核心引擎/Live：`#38BDF8` (System Core Plasma)
  - 零缺陷驗證：`#10B981` (Zero-Defect PASS)

---

## 🗂️ 六、 快速呼叫指針

- **通用 13 頁母片簡報**：[forge_concept_sheet_template.pptx](file:///C:/Users/user/.gemini/antigravity/worktrees/260803_opencode/lets_get_started/00_DESIGN_SKELETONS/slides/forge_concept_sheet_template.pptx)
- **商業 12 頁專用簡報**：[commercial_12_template.pptx](file:///C:/Users/user/.gemini/antigravity/worktrees/260803_opencode/lets_get_started/00_DESIGN_SKELETONS/slides/commercial_12_template.pptx)
- **黑方 10 頁黑客松簡報**：[hackathon_10_template.pptx](file:///C:/Users/user/.gemini/antigravity/worktrees/260803_opencode/lets_get_started/00_DESIGN_SKELETONS/slides/hackathon_10_template.pptx)
- **全域五主題色盤檔**：[palette.json](file:///C:/Users/user/.gemini/antigravity/worktrees/260803_opencode/lets_get_started/00_DESIGN_SKELETONS/tokens/palette.json)
- **商業 12 頁色盤檔**：[commercial_12_palette.json](file:///C:/Users/user/.gemini/antigravity/worktrees/260803_opencode/lets_get_started/00_DESIGN_SKELETONS/tokens/commercial_12_palette.json)
- **黑客松 10 頁色盤檔**：[hackathon_10_palette.json](file:///C:/Users/user/.gemini/antigravity/worktrees/260803_opencode/lets_get_started/00_DESIGN_SKELETONS/tokens/hackathon_10_palette.json)
- **全景五套色板圖**：[palette_master_penta_swatch.png](file:///C:/Users/user/.gemini/antigravity/worktrees/260803_opencode/lets_get_started/00_DESIGN_SKELETONS/tokens/palette_master_penta_swatch.png)
- **字體規範檔**：[typography.json](file:///C:/Users/user/.gemini/antigravity/worktrees/260803_opencode/lets_get_started/00_DESIGN_SKELETONS/tokens/typography.json)
- **短影音範本**：[short_form_4step_hook.md](file:///C:/Users/user/.gemini/antigravity/worktrees/260803_opencode/lets_get_started/00_DESIGN_SKELETONS/scripts/short_form_4step_hook.md)
