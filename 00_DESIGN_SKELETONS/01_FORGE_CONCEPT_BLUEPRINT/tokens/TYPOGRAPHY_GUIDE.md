# PHANToM Grid :: Forge Blueprint Typography Guide & Chinese Pairing (TYPOGRAPHY_GUIDE.md)
> **規範版本**：`v1.0.0-TYPOGRAPHY-FORGE`  
> **核心哲學**：古典碑銘襯線體 ✕ 現代工業等寬與無襯線體，平衡「帝國歷史厚重感」與「軍事藍圖精準感」。

---

## 🏛️ 一、 英文字型四階排版階層 (English L1 ~ L4 Font Hierarchy)

| 層級 | 角色定位 | 應用位置 | 推薦商用 / 開源字型 | 關鍵排版設定與特徵 |
| :--- | :--- | :--- | :--- | :--- |
| **L1 陣營主標** | 古典碑銘襯線體 (Imperial Serif) | 頂部大標題 `FORGE`、陣營旗號 | **Cinzel** (Google Fonts)、Trajan Pro、Cormorant Garamond | 全大寫 (All-Caps)、金屬漸層或金色、標準字距、銳利三角襯線 |
| **L2 載具型號** | 官方檔案碑銘體 (Document Serif) | 艦級名稱 `BASTION-CLASS`、型號標籤 | **Cinzel Bold**、Georgia Bold、Times New Roman Bold | 全大寫、深炭灰純色印刷感、緊湊行距、官方嚴肅性 |
| **L3 副標與標籤**| 工業幾何無襯線體 (Industrial Sans) | `STEEL UNITES WORLDS`、`SIDE VIEW`、`TOP VIEW`、能力值評級 (S, A+, B) | **DIN 1451 / Bahnschrift**、Montserrat Bold、Rajdhani / Chakra Petch | 全大寫、粗體、刻意拉寬字距 (+100~200 Tracking)、冷靜機械感 |
| **L4 數據與內文**| 技術等寬體 (Technical Monospace) | 尺寸標註 `LENGTH 1,245 m`、世界觀短文、各部隊技術參數 | **JetBrains Mono**、Roboto Mono、Share Tech Mono | 等寬字符、開啟表格數字 (`tnum`) 與斜槓零 (`zero`)、極小字級、高對比 |

---

## 🇹🇼 二、 繁體中文字體對應搭配指南 (Traditional Chinese Pairing)

若要在繁體中文中做出同樣的「古典帝國歷史感」與「現代工程藍圖感」，推薦以下字體矩陣：

| 層級 | 英文原版對應 | 繁體中文字體搭配 | 替代免費商用方案 | 排版設定與視覺語意 |
| :--- | :--- | :--- | :--- | :--- |
| **L1 陣營主標** | Cinzel (古典碑銘體) | **漢儀宋韻 / 康熙字典體** | **思源宋體 (Source Han Serif) Heavy / ExtraBold** | 橫細豎粗、筆端帶銳利三角雕刻感，展現帝國權威與古典鑄鐵重工業感 |
| **L2 載具型號** | Cinzel Bold | **蒙納超剛黑 / 造字工房力黑** | **思源宋體 Bold 或 源石黑體** | 橫平豎直、厚重穩固，呈現官方軍事檔案之肅穆莊嚴感 |
| **L3 副標與視圖**| DIN 1451 / Montserrat | **台北黑體 (Taipei Sans TC) Bold** | **思源黑體 (Source Han Sans) Heavy** | 筆畫簡約俐落、幾何倒角明確，拉開字距 `+0.12em` 呈現嚴密工程藍圖感 |
| **L4 數據與短文**| JetBrains Mono | **凝書體 / 霞鶩文楷 等寬版** | **台北黑體 Regular / 思源等寬 (HW)** | 緊湊清晰、易讀性高，微帶工業金屬印刷機之打字刻印質感 |

---

## 📋 三、 字級與行距速查對照表 (9:16 Portrait vs 16:9 Landscape)

```
[L1 陣營大標]   9:16 -> 54~64pt (Tracking: +0.25em)  |  16:9 -> 44~52pt
[L2 載具名稱]   9:16 -> 38~44pt (Tracking: +0.10em)  |  16:9 -> 32~38pt
[L3 視圖標籤]   9:16 -> 20~24pt (Tracking: +0.18em)  |  16:9 -> 18~22pt
[L4 數據尺寸]   9:16 -> 14~16pt (Mono Tabular)       |  16:9 -> 12~14pt
[L4 註解說明]   9:16 -> 12~14pt (Line-Height: 1.5)   |  16:9 -> 11~13pt
```
