# PHANToM GRID :: 35 骨架色板全要素總陣列白皮書 (v16.0.0 Full Canon)
> **立憲版本**：`v16.0.0-SOVEREIGN-FULL-CANON` | 最高統帥 Jack Hu 親裁立憲 ✕ 指揮官小米蓋印  
> **資產全域存證位置**：  
> - 本地工作樹：`00_DESIGN_SKELETONS/`  
> - 本地二階庫：`04_功能模組庫_Level2_Modules/00_DESIGN_SKELETONS/`  
> - 雲端硬碟母庫：`G:\我的雲端硬碟\260803_opencode\04_功能模組庫_Level2_Modules\00_DESIGN_SKELETONS/`  

---

## 🏛️ 一、架構總覽 (14 大原子主題 ✕ 32 款綜合混搭板 ✕ 4 大高階視效組件)

```
                    【PHANToM GRID 35 骨架視覺系統 (v16.0.0)】
                                       │
     ┌─────────────────────────────────┼─────────────────────────────────┐
     ▼                                 ▼                                 ▼
【14 款原子單獨骨架】           【32 款綜合混搭色板】             【4 大高階組件與字幕】
(Pure Faction Atoms)           (Composite Hybrids)               (Outro & Telemetry HUD)
• 01 工程藍圖灰橘               • A 跨頁節奏板 (01~03)            • DUAL_GOLDEN_LAURELS (榮耀金雙桂冠)
• 02 深空血紅黑金               • B 語意疊加板 (04~31)            • AMBER_CLIMAX_SUBTITLE (琥珀高潮字幕)
• 03 聖殿白金海軍藍             • C 關鍵字觸發板 (09~32)          • TIME_DILATION_HOOK_PAIR (反差腳本)
• 04 生態穹頂白綠金                                               • TACTICAL_HUD_TELEMETRY (艦橋全息 HUD)
• 05 黑曜金電漿
• 06 紅白機甲戰術 (Gundam)
• 07 電漿青藍突擊 (Striker)
• 08 白金電路機甲 (Factory Gate)
• 09 宇宙世紀全明星 (UC All-Star)
• 10 迪坦斯暗夜特戰 (Titans Navy)
• 11 赤紅統帥重裝 (Sazabi Red)
• 12 德姆紫黑重砲 (Dom Purple)
• 13 攻擊自由皇家 (Strike Freedom)
• 14 斑鳩四聯裝翠綠 (Ikaruga Green)
```

---

## 🎨 二、14 大原子單獨骨架色板定義表 (Pure Faction Atoms)

| 編號 | 骨架名稱 | 模式 | 60% 底色 | 20% 主色 | 15% 次色 | 5% 強調色 | 專屬特性 / 補充色 |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **01** | `01_FORGE_BLUEPRINT` | 亮色 | `#F4F3EF` | `#1F2428` | `#B45309` | `#EA580C` | 羊皮白工程藍圖、R&D 架構書首選 |
| **02** | `02_CRIMSON_VOID` | 深色 | `#0A0A0C` | `#991B1B` | `#D97706` | `#DC2626` | 帝國血紅黑金、高燃戰鬥短影音 |
| **03** | `03_AURELIAN_FLEET` | 亮色 | `#F8FAFC` | `#B48A4E` | `#0F172A` | `#D97706` | 聖殿白金海軍藍、旗艦路演尊榮感 |
| **04** | `04_SYLVAN_BIOSPHERE` | 亮色 | `#FAFAF7` | `#065F46` | `#1E293B` | `#D97706` | 生態穹頂白綠金、生醫永續與 ESG |
| **05** | `05_OBSIDIAN_PLASMA` | 深色 | `#090A0F` | `#E5C17B` | `#38BDF8` | `#06B6D4` | 黑曜金電漿、品牌終局轉換 CTA |
| **06** | `06_STRIKE_GUNDAM_MECHA` | 亮色 | `#F8FAFC` | `#1E293B` | `#64748B` | `#DC2626` | 電漿青 `#06B6D4`、具身機器人原型 |
| **07** | `07_CYBER_BLUE_STRIKER` | 深色 | `#0F172A` | `#06B6D4` | `#334155` | `#F97316` | 核心赤紅 `#EF4444`、邊緣遙測極速算子 |
| **08** | `08_AURELIAN_CIRCUIT_MECHA`| 亮色 | `#F8FAFC` | `#334155` | `#06B6D4` | `#B48A4E` | 電路翡翠綠 `#16A34A`、工廠全綠通關門禁 |
| **09** | `09_UC_ALLSTAR_GUNDAM` | 深色 | `#07090E` | `#1D4ED8` | `#F8FAFC` | `#DC2626` | 琥珀金 `#F59E0B`、多智能體蜂群矩陣 |
| **10** | `10_TITANS_STEALTH_NAVY` | 深色 | `#1E2542` | `#18181B` | `#F8FAFC` | `#F59E0B` | 警報緋紅 `#EF4444`、零信任 PUF 晶片審計 |
| **11** | `11_SAZABI_COMMANDER_RED` | 深色 | `#0B0C0E` | `#DC2626` | `#F8FAFC` | `#E5C17B` | 深赤紅 `#991B1B`、統帥重裝旗艦 Keynote |
| **12** | `12_DOM_HEAVY_ARTILLERY` | 深色 | `#090A0F` | `#6D599A` | `#64748B` | `#E11D48` | 純白標線 `#F8FAFC`、重砲多模態批次突擊 |
| **13** | `13_STRIKE_FREEDOM_ROYAL` | 深色 | `#111318` | `#F8FAFC` | `#D97706` | `#DC2626` | 寶藍 `#1D4ED8`、皇家飛翼龍騎兵蜂群 |
| **14** | `14_IKARUGA_QUAD_CANNON` | 亮色 | `#F8FAFC` | `#1E293B` | `#10B981` | `#F59E0B` | 槍鐵灰 `#475569`、四重閉環防禦矩陣 |

---

## 🔀 三、32 款綜合混搭色板 (Composite Hybrids)

### 類別 A：跨頁節奏板 (Cross-Page Rhythm Skeletons)
1. **HYBRID_01_COMMERCIAL_12_PAGE**：商業 12 頁白金尊榮版 (75% 亮色 + 25% 深色轉折)
2. **HYBRID_02_HARDCORE_GEEK**：硬核極客黑白金 (80% 01 藍圖 + 20% 02 深空血紅)
3. **HYBRID_03_RED_BLUE_WARGAME**：紅藍對抗演練版 (01 藍圖 + 02 血紅 + 05 黑曜金)

### 類別 B：語意疊加板 (Semantic Overlay Skeletons)
4. **HYBRID_04_HACKATHON_10_PAGE_DARK_OPS**：黑客松 10 頁暗黑攻堅版 (100% 暗色高對比)
5. **HYBRID_05_LIGHT_WARROOM**：白晝作戰指揮室
6. **HYBRID_06_ESG_SMART_MFG**：永續智能製造版 (01 藍圖 + 04 生態)
7. **HYBRID_07_BIOMED_FINTECH**：生醫金融跨域版
8. **HYBRID_08_AI_OVERCLOCK**：超頻戰鬥版
9. **HYBRID_13_ROBOTICS_SHOWCASE**：具身智能機器人展現板 (06 機甲 + 01 藍圖)
10. **HYBRID_15_EDGE_TELEMETRY**：端側邊緣高速遙測板 (07 突擊 + 05 黑曜電漿)
11. **HYBRID_17_SOVEREIGN_FACTORY_GATE**：主權自舉工廠門禁板 (08 白金電路 + 03 聖殿)
12. **HYBRID_19_NEXUS_ALLSTAR_SWARM**：聯邦核心全明星蜂群板 (09 全明星 + 06 機甲)
13. **HYBRID_23_STEALTH_PUF_AUDIT**：暗夜匿蹤 PUF 晶片審計板 (10 迪坦斯 + 01 藍圖)
14. **HYBRID_25_COMMANDER_FLAGSHIP_KEYNOTE**：統帥赤紅旗艦宣講板 (11 沙薩比 + 03 聖殿)
15. **HYBRID_27_HEAVY_ARTILLERY_BLITZ**：紫黑重砲多模態突擊板 (12 德姆 + 02 血紅)
16. **HYBRID_29_ROYAL_DRAGOON_FLAGSHIP**：皇家龍騎兵全域旗艦板 (13 攻擊自由 + 05 黑曜電漿)
17. **HYBRID_31_IKARUGA_FOUR_GATE_MATRIX**：斑鳩四聯裝四圖一表矩陣板 (14 斑鳩 + 08 白金電路)

### 類別 C：關鍵字智能觸發板 (Keyword Dispatch Triggers)
18. **HYBRID_09_TRIGGER_SPEC** -> 觸發 `01_FORGE_BLUEPRINT`
19. **HYBRID_10_TRIGGER_COMMERCIAL** -> 觸發 `HYBRID_01_COMMERCIAL_12_PAGE`
20. **HYBRID_11_TRIGGER_HACKATHON** -> 觸發 `HYBRID_04_HACKATHON_10_PAGE_DARK_OPS`
21. **HYBRID_12_TRIGGER_BIO_GROWTH** -> 觸發 `04_SYLVAN_BIOSPHERE`
22. **HYBRID_14_TRIGGER_MECHA_ROBOTICS** -> 觸發 `06_STRIKE_GUNDAM_MECHA`
23. **HYBRID_16_TRIGGER_EDGE_TELEMETRY** -> 觸發 `07_CYBER_BLUE_STRIKER`
24. **HYBRID_18_TRIGGER_SOVEREIGN_GATE** -> 觸發 `08_AURELIAN_CIRCUIT_MECHA`
25. **HYBRID_20_TRIGGER_NEXUS_ALLSTAR** -> 觸發 `09_UC_ALLSTAR_GUNDAM`
26. **HYBRID_21_TRIGGER_TIME_DILATION** -> 觸發 `TIME_DILATION_HOOK_PAIR`
27. **HYBRID_22_TRIGGER_TACTICAL_HUD** -> 觸發 `TACTICAL_HUD_TELEMETRY_UI`
28. **HYBRID_24_TRIGGER_STEALTH_PUF** -> 觸發 `10_TITANS_STEALTH_NAVY`
29. **HYBRID_26_TRIGGER_COMMANDER_RED** -> 觸發 `11_SAZABI_COMMANDER_RED`
30. **HYBRID_28_TRIGGER_DOM_ARTILLERY** -> 觸發 `12_DOM_HEAVY_ARTILLERY`
31. **HYBRID_30_TRIGGER_STRIKE_FREEDOM** -> 觸發 `13_STRIKE_FREEDOM_ROYAL`
32. **HYBRID_32_TRIGGER_IKARUGA** -> 觸發 `14_IKARUGA_QUAD_CANNON`

---

## 🌟 四、4 大高階視效與遙測組件 (Outro & Telemetry HUD)

1. **`DUAL_GOLDEN_LAURELS`（榮耀金雙桂冠背書組件）**
   - 應用：投影片封面、封底、評審結論與第一名放行標誌。
   - 色彩：`#EAB308` 亮金桂冠花環 + `#FFFFFF` 純白高對比標題。
   - 光效：`rgba(234, 179, 8, 0.35)` 柔和漫射外光暈。

2. **`AMBER_CLIMAX_SUBTITLE`（情緒高點琥珀亮黃字幕）**
   - 應用：短影音高潮轉折幀（如 *"This thing looks absolutely unstoppable"*）。
   - 色彩：`#FACC15` 琥珀明黃。
   - 描邊：`6px solid #000000` 純黑外描邊 + `0px 4px 12px rgba(0,0,0,0.85)` 陰影。

3. **`TIME_DILATION_HOOK_PAIR`（反差對比鉤子腳本組件）**
   - 應用：前 3 秒極限反差鉤子（Hook Phase）。
   - 劇本公式：`"Why spend 4 hours in manual drafting..."` (暗色沮喪) ➔ `"When PHANToM Grid solves it in 1.85us!"` (亮金引爆)。

4. **`TACTICAL_HUD_TELEMETRY_UI`（軌道艦橋戰術 HUD 全息遙測組件）**
   - 應用：好萊塢 1440P 演示影片側邊遙測資訊看板、TUI 控制台視窗。
   - 樣式：`rgba(15, 23, 42, 0.92)` 深空霧面背板 + `1px solid #06B6D4` 電漿青發光邊框。

---

## 🛠️ 五、終端調用與微秒路由命令 (CLI Usage)

```bash
# 1. 查詢特定機甲主題
python 00_DESIGN_SKELETONS/palette_dispatcher.py "gundam mecha"

# 2. 查詢沙薩比統帥紅
python 00_DESIGN_SKELETONS/palette_dispatcher.py "sazabi"

# 3. 查詢雙桂冠組件
python 00_DESIGN_SKELETONS/palette_dispatcher.py "DUAL_GOLDEN_LAURELS"

# 4. 查詢時間膨脹反差腳本
python 00_DESIGN_SKELETONS/palette_dispatcher.py "time dilation"

# 5. 商業 12 頁簡報調用
python 00_DESIGN_SKELETONS/palette_dispatcher.py "commercial pitch"
```

---
*PHANToM GRID 秘書長小米 ✕ 最高統帥 Jack Hu 雙簽存證。*
