# image-vision-sidecar

讓**純文字模型**（DeepSeek、GLM、Kimi 等無視覺模型）間接讀圖的 Vision Sidecar 技能。

把 PNG / JPG / PDF / PPTX / DOCX 中的圖片抽出來 → 送給 **Groq 免費 Vision API** → 輸出繁體中文 Markdown 描述 → 交給主模型繼續處理。

> ⚠️ **適用對象**：你的主模型**不支援視覺**時才需要這個。若你用的是 Claude、GPT-5.6 Luna、Gemini 等多模態模型，直接把圖餵給主模型就好，不需要本工具。

## 為什麼需要它

很多便宜好用的模型（如 DeepSeek V4 Flash、GLM-5.2）是**純文字**——給它 PDF 會回「this model does not support pdf input」。但教學教材、講義、試題常常充滿圖片與圖表。

這個 sidecar 就是那個「中間人」：免費、免裝大型模型、純 Python 腳本。

## 安裝

```bash
# 1. 安裝套件
pip install -r requirements.txt

# 2. 申請免費 Groq API key（https://console.groq.com/）
#    儲存方式二選一：
#    - 環境變數：GROQ_API_KEY=<你的key>
#    - 或檔案：echo <你的key> > ~/.groq_api_key
```

### 給 Agent 使用（SKILL 方式）

- **OpenCode**：把整個資料夾放進 `~/.config/opencode/skills/image-vision-sidecar/`
- **Claude Code**：放進 `~/.claude/skills/image-vision-sidecar/`
- 或直接告訴 agent：「用 vision.py 讀這份檔案」

## 使用

```bash
python vision.py <檔案路徑> [--mode describe|ocr] [--output <路徑>] [--model <模型>]
```

| 參數 | 說明 |
|------|------|
| `--mode describe` | 詳細描述圖片（預設） |
| `--mode ocr` | 只抽圖中文字，表格轉 Markdown |
| `--output` | 指定輸出檔（預設 `<檔名>.vision.md`） |
| `--model` | 指定 Vision 模型（預設自動偵測 Groq 在線模型） |

## 支援格式

| 格式 | 處理方式 |
|------|---------|
| PNG / JPG / WEBP / BMP / GIF | 直接送圖 |
| PDF | 每頁轉 150dpi PNG 逐頁描述 |
| PPTX | 抽出每頁投影片的圖片 |
| DOCX | 抽出內嵌圖片 |

## 輸出範例

```markdown
# Vision Sidecar 報告 — 115P_Math.pdf

## 來源
- 檔案：`.../115P_Math.pdf`
- 抽出圖片數：14
- 描述模型：`qwen/qwen3.6-27b`
- 模式：describe

## 圖片描述

### 圖 1 — 第1頁
**描述：** 考試說明頁……（繁體中文完整描述）
```

## 成本

- Groq 免費方案（rate limit 內）
- 14 頁 PDF 約 5–8 分鐘跑完（每頁 20–40 秒）

## ⚠️ 隱私提醒

檔案內容會上傳到 Groq（美國伺服器）。**處理學生個資、成績、未公開試題前，務必先脫敏**（換掉姓名、學號）再送。

## 注意事項

- Groq 免費方案有速率限制，大量圖片可能觸發限流，稍後重試即可。
- Groq 的模型可能下架（例如 `meta-llama/llama-4-scout` 已於 2026-08 下架），
  本工具每次執行會自動檢查在線模型；失效時用 `--model` 指定新的。
- 測試環境：Windows + Python 3.14。macOS/Linux 尚未實測。

## 授權

MIT License
