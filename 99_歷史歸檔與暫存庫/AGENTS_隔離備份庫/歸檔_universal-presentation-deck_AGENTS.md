# AGENTS.md - AI Agent 安裝與使用指引

當你讀到這個 repo，或使用者說「安裝 universal-presentation-deck」「裝這個通用簡報技能」「把 repo 轉成簡報 skill」時，依下列步驟處理。

## 這是什麼

`universal-presentation-deck` 是一個通用型簡報產製 skill。它能把主題、教材、文件、筆記、既有 `.pptx`，或另一個 repo 的 README / docs / 內容檔，整理成一份可編輯、可驗證的 `.pptx` 簡報。

預設零金鑰，不需要 OpenAI / Firebase / 任何 API key。視覺以 PowerPoint 原生元件、PptxGenJS、表格、形狀、流程圖、色塊與圖示完成。

## 安裝步驟

### 方式 A：安裝腳本

```powershell
git clone https://github.com/mathruffian-dot/universal-presentation-deck.git
Set-Location universal-presentation-deck
python install.py
```

`install.py` 會偵測 Claude Code、OpenCode、Codex 等常見技能資料夾，並把 `skill/` 複製成 `universal-presentation-deck`。

### 方式 B：手動複製

把本 repo 的 `skill/` 目錄複製到你的技能資料夾，並改名為 `universal-presentation-deck`。

安裝後重新啟動或重新整理 agent。

## 執行需求

- Python 3.8+
- Node.js（用 PptxGenJS 生成 `.pptx`）
- 若環境已有 `pptx` 或 `presentations` skill，生成簡報時應讀取其技術規範
- 不需要任何 API 金鑰

## 觸發範例

- 「用 universal-presentation-deck 把這份文件做成研習簡報」
- 「把這個 GitHub repo 整理成專案介紹投影片」
- 「幫我把這份 README 做成 10 頁簡報」
- 「幫我檢查這份 PPT，改得更清楚」
- 「用通用簡報 skill 做一份研究摘要」

## Agent 注意事項

- 不要把 repo 檔案清單直接塞成投影片，要先萃取觀眾需要理解的主線。
- 不要讀取或輸出 `.env`、token、私人設定或個資。
- 預設產出可編輯 `.pptx`，不要把整份簡報做成不可編輯圖片。
- 產出前要做縮圖或視覺檢查，確認沒有文字溢出、重疊或版面失衡。
- 涉及本機檔案時，清楚回報完整檔案位置。
