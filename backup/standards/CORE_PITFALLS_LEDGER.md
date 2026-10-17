
---

### 🏛️ §3.4.58 `.md` ✕ `.mmd` 雙副檔名語法邊界隔離防死黑天條 (Rule 58: Strict Syntax Boundary Mandate)

> **最高立憲意志（霸丸總指揮官 Jack Hu ✕ 執行秘書 小米 2026-10-17 共同裁定法定落款）**：
> 「.md 是綜合大禮盒，.mmd 是純圖紙零件！全軍嚴禁混寫語法！
> 凡在 .mmd 內混入 Markdown 標題或反引號圍欄、或在 .md 內漏掉 mermaid 盒子者，
> 視為嚴重破壞渲染管線之違紀行為，海關安檢署一律一票否決硬熔斷！」
> **[ RATIFIED & CO-SIGNED BY: 🎖️ COMMANDER JACK HU ✕ 👩‍💼 EXECUTIVE SECRETARY XIAOMI ]**

#### 一、 雙副檔名剛性編輯邊界鐵律 (Syntax Isolation Invariant)
1. **獨立圖紙 `.mmd` 檔案（專供機器讀取與自動化轉向量圖）**：
   - **嚴格純淨性**：第一行必須頂格書寫純 Mermaid 關鍵字（如 `graph TD`、`sequenceDiagram`、`stateDiagram-v2`）。
   - **三絕對禁令**：
     * ❌ 嚴禁包含任何 Markdown 標題（如 `# 圖一`、`### 拓撲圖`）。
     * ❌ 嚴禁使用代碼區塊圍欄（嚴禁開頭寫 ````mermaid`，嚴禁結尾打 ````）。
     * ❌ 嚴禁包含任何表格語法（`| --- |` 必須獨立存為 `.csv`）。
2. **白皮書母本 `.md` 檔案（專供人眼檢閱與 VS Code 原生開箱即看）**：
   - **開關盒子封口天則**：在 Markdown 內嵌圖表時，開頭必須為 ````mermaid`，結尾必須有 ```` 封口，並與前後文字保留空行呼吸隔離。
   - **表一獨立性**：表一必須使用標準 Markdown 表格語法（`| --- |`），絕對嚴禁將表一塞入 ````mermaid` 代碼塊內！

#### 二、 海關門禁死卡標準 (Gate-Before-Ship SOP)
- 凡執行工兵（小幫手）提交資產時，海關靜態掃描器實施以下硬熔斷：
  1. 掃描 `docs/blueprints/*.mmd`：若匹配到 `^#+` 或 `^``` `，直接判定語法死黑，退件重修！
  2. 掃描 `SPEC_XX.md`：若 Mermaid 區塊缺少閉合圍欄（Unclosed code block），直接攔截退件！