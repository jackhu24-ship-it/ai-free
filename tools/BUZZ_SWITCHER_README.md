# Buzz AI Provider 切換工具 (buzz-switch-provider.ps1)

## 為什麼需要這個工具？
在 2026 年 8 月的 Buzz v0.4.25 版本中，官方的「Buzz shared compute」免費雲端算力尚未開放給所有版本使用。
因此，我們改用 **OpenAI-compatible** 模式，將 Buzz 的大腦串接到本機的 **Ollama (qwen2.5:3b)**。

為了避免未來忘記如何切換回來，或者當 Ollama 沒開時 Buzz 機器人停擺，特地開發此腳本。

## 使用方式
- `.\buzz-switch-provider.ps1 ollama` : 強制切換為本機 Ollama 模式。
- `.\buzz-switch-provider.ps1 cloud` : 強制切換為 Buzz 雲端模式。
- `.\buzz-switch-provider.ps1 auto` : 自動偵測 Ollama 是否開啟，智能切換。
- `.\buzz-switch-provider.ps1 save-cloud` : 備份目前的雲端設定。

## 作用原理
此腳本會直接修改 Buzz 的全域設定檔：
C:\Users\user\AppData\Roaming\xyz.block.buzz.app\agents\global-agent-config.json

