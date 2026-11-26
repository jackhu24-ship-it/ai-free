# PHANToM Grid :: Design Skeletons & Visual System (00_DESIGN_SKELETONS)
> **全軍設計體系版本**：`v16.0.0-SOVEREIGN-FULL-CANON`  
> **最高立憲原則**：14 大戰艦/機甲原子主題全要素封裝、32 款綜合混搭色板、4 大高階視效與遙測組件、視覺與內容解耦、參數化 Design Tokens (JSON/CSS/Tailwind/PBR)、雙簡報母片 (商業12頁 ✕ 黑客松10頁 ✕ 13頁母片總庫)、四段式短影音高轉換漏斗閉環、微秒級關鍵字路由器 (`palette_dispatcher.py`)、統帥休整第一 (Zero Burden)。

---

## 🏛️ 一、 設計體系總綱與 14 大原子旗艦主題矩陣 (14-Theme Full Canon Matrix)

本資料夾為 PHANToM Grid 跨專案、跨賽事與多模態資產之**「全域設計系統與模板骨架總庫（Design System & Skeleton Master Repository）」**。  
涵蓋白晝工程藍圖、深空實戰、聖殿旗艦發布、生態綠能、黑曜電漿、鋼彈機甲、端側突擊、自舉工廠、宇宙世紀、迪坦斯特戰、沙薩比統帥紅、德姆重砲、攻擊自由皇家到斑鳩四聯裝的全鏈路視覺閉環：

| 序號 | 骨架代號 | 視覺基調 | 模式 | 核心色彩比例 (Distribution) | 核心適用場景 |
| :---: | :--- | :--- | :---: | :--- | :--- |
| **01** | `01_FORGE_BLUEPRINT` | 工程藍圖灰橘 | 亮色 | 60% 羊皮白 (`#F4F3EF`) / 20% 槍鐵灰 (`#1F2428`) / 15% 帝國黃銅 (`#B45309`) / 5% 熔爐熾橘 (`#EA580C`) | 技術白皮書、硬體規格書、工程研發報告、CAD 圖紙排版 |
| **02** | `02_CRIMSON_VOID` | 深空血紅黑金 | 深色 | 55% 虛無黑 (`#0A0A0C`) / 25% 帝國血紅 (`#991B1B`) / 15% 聖殿金 (`#D97706`) / 5% 離子赤紅 (`#DC2626`) | 紅隊演練、高張力競品攻防、短影音爆款吸睛開局 |
| **03** | `03_AURELIAN_FLEET` | 聖殿白金海軍藍 | 亮色 | 50% 陶瓷白 (`#F8FAFC`) / 25% 皇家金 (`#B48A4E`) / 20% 海軍藍 (`#0F172A`) / 5% 反物質金 (`#D97706`) | 旗艦產品發布、核心技術壁壘展示、頂級機構合作提案 |
| **04** | `04_SYLVAN_BIOSPHERE` | 生態穹頂白綠金 | 亮色 | 50% 象牙白 (`#FAFAF7`) / 25% 祖母綠 (`#065F46`) / 20% 墨黑 (`#1E293B`) / 5% 琥珀金 (`#D97706`) | 永續能源、碳中和倡議、生醫健康、生態系統循環 |
| **05** | `05_OBSIDIAN_PLASMA` | 黑曜金電漿版 | 深色 | 55% 黑曜石 (`#090A0F`) / 25% 香檳金 (`#E5C17B`) / 15% 天藍 (`#38BDF8`) / 5% 電漿青 (`#06B6D4`) | 頂級品牌揭曉、高階商業路演、短影音最終 CTA |
| **06** | `06_STRIKE_GUNDAM_MECHA` | 紅白機甲戰術版 | 亮色 | 60% 珍珠白 (`#F8FAFC`) / 20% 暗鈦灰 (`#1E293B`) / 15% 戰術冷灰 (`#64748B`) / 5% 赤紅利刃 (`#DC2626`) | 具身機器人控制、硬體原型機展示、MuJoCo 物理驗證 |
| **07** | `07_CYBER_BLUE_STRIKER` | 電漿青藍突擊版 | 深色 | 60% 深海軍藍 (`#0F172A`) / 20% 電漿青藍 (`#06B6D4`) / 15% 暗鈦灰 (`#334155`) / 5% 安全橘 (`#F97316`) | 高頻演算法推論、端側遙測串流、SRAM 微秒級視覺 |
| **08** | `08_AURELIAN_CIRCUIT_MECHA`| 聖殿白金電路機甲 | 亮色 | 60% 陶瓷白 (`#F8FAFC`) / 20% 戰術冷鈦灰 (`#334155`) / 15% 電漿青藍 (`#06B6D4`) / 5% 皇家金 (`#B48A4E`) | 主權自舉工廠、ASIL-D 四大安全門禁全綠驗收 |
| **09** | `09_UC_ALLSTAR_GUNDAM` | 宇宙世紀全明星 | 深色 | 55% 深空黑 (`#07090E`) / 25% 聯邦藍 (`#1D4ED8`) / 15% 裝甲純白 (`#F8FAFC`) / 5% 經典紅 (`#DC2626`) | 多智能體蜂群協同 (Swarm)、核心控制中樞 |
| **10** | `10_TITANS_STEALTH_NAVY` | 迪坦斯暗夜特戰 | 深色 | 55% 暗夜海軍藍 (`#1E2542`) / 25% 消光炭黑 (`#18181B`) / 15% 盾牌冷白 (`#F8FAFC`) / 5% 警告金橘 (`#F59E0B`) | 零信任安全架構、PUF 晶片防篡改審計、微秒熔斷 |
| **11** | `11_SAZABI_COMMANDER_RED` | 赤紅統帥重裝旗艦 | 深色 | 45% 統帥赤紅 (`#DC2626`) / 30% 黑曜炭黑 (`#0B0C0E`) / 15% 裝甲純白 (`#F8FAFC`) / 10% 香檳金 (`#E5C17B`) | 統帥主題演講 (Keynote)、高算力重載模型發表 |
| **12** | `12_DOM_HEAVY_ARTILLERY` | 德姆紫黑重砲突擊 | 深色 | 50% 戰術紫羅蘭 (`#6D599A`) / 30% 深曜石黑 (`#090A0F`) / 15% 槍鐵灰 (`#64748B`) / 5% 單眼赤紅 (`#E11D48`) | 多模態批次管線、重型張量吞吐攻堅 |
| **13** | `13_STRIKE_FREEDOM_ROYAL` | 攻擊自由黑金白皇家 | 深色 | 50% 黑曜鋼黑 (`#111318`) / 25% 陶瓷純白 (`#F8FAFC`) / 15% 皇家鍛造金 (`#D97706`) / 10% 高熱緋紅 (`#DC2626`) | 皇家飛翼展示、分散式 DRAGOON 代理蜂群大會 |
| **14** | `14_IKARUGA_QUAD_CANNON` | 斑鳩四聯裝翠綠戰術 | 亮色 | 60% 陶瓷純白 (`#F8FAFC`) / 20% 戰術海軍藍 (`#1E293B`) / 15% 精靈翠綠 (`#10B981`) / 5% 警告琥珀橘 (`#F59E0B`) | 四圖一表工程閉環、四聯裝精準打擊路演 |

---

## 📁 二、 全庫標準化目錄結構樹 (00_DESIGN_SKELETONS)

```plaintext
00_DESIGN_SKELETONS/
├── tokens/
│   ├── palette.json                  # 14 套原子主題 + 32 混搭板 + 4 大組件 (v16.0.0)
│   ├── typography.json               # 雙軌字體 (Cinzel/DIN/Mono) 與短影音字幕 (Montserrat ExtraBold)
│   ├── palette.css                   # 全域 CSS 自訂變數與 [data-theme] 選擇器
│   ├── tailwind_tokens.js            # Tailwind CSS 模組化配置擴展檔
│   ├── pbr_materials.json            # 3D 物理渲染材質庫 (Arnold / Blender / UE5)
│   ├── palette_master_14_swatch.png  # 2560x1440 QHD 14 大主題總觀測看板
│   ├── palette_master_penta_swatch.png # 1920x1080 5 大基礎主題對照盤
│   ├── commercial_12_palette.json    # 商業 12 頁簡報專用色板
│   ├── hackathon_10_palette.json     # 黑客松 10 頁簡報專用色板
│   ├── commercial_12_swatch.png      # 商業簡報色票可視化圖
│   └── hackathon_10_swatch.png       # 黑客松簡報色票可視化圖
│
├── slides/
│   ├── commercial_12_template.pptx   # 商業 12 頁專用母片 (75% 亮色 + 25% 深色)
│   ├── hackathon_10_template.pptx    # 黑客松 10 頁專用母片 (100% 暗色高對比)
│   └── forge_concept_sheet_template.pptx  # 五合一概念母片總庫 (13 頁完整版)
│
├── scripts/
│   └── short_form_4step_hook.md      # 四段式短影音高轉換腳本閉環範本
│
├── MASTER_PALETTE_SKELETONS.json     # 統一調用 JSON 總檔 (v16.0.0 SSOT)
├── MASTER_PALETTE_SKELETONS_v16.json # 歷史版本存證總檔
├── PALETTE_35_VARIANTS_MATRIX.md     # 35 款骨架全要素矩陣白皮書
├── palette_dispatcher.py             # 微秒級主題/關鍵字動態路由器
└── README.md                         # 體系總綱與索引說明書 (本文件)
```

---

## ⚡ 三、 微秒級動態路由器 (`palette_dispatcher.py`)

支援終端命令列直接查詢與 Python 程式碼引用：

```bash
# 終端命令列查詢
python 00_DESIGN_SKELETONS/palette_dispatcher.py "sazabi"
python 00_DESIGN_SKELETONS/palette_dispatcher.py "gundam mecha"
python 00_DESIGN_SKELETONS/palette_dispatcher.py "commercial pitch"
python 00_DESIGN_SKELETONS/palette_dispatcher.py "DUAL_GOLDEN_LAURELS"
```

```python
# Python 程式碼引用
from palette_dispatcher import resolve_palette

# 輸入自然語言或關鍵字，自動返回對應 Token 與邊界守衛
theme = resolve_palette("robotics mecha")
print(theme["matched_target"]) # '06_STRIKE_GUNDAM_MECHA'
print(theme["theme_tokens"]["ratios"])
```

---
*PHANToM GRID 秘書長小米 ✕ 最高統帥 Jack Hu 雙簽存證。*
