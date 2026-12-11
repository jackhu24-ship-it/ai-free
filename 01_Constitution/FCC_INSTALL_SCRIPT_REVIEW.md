# FCC Windows 安裝腳本審查報告（只讀審查，未執行）

- 審查對象：`https://raw.githubusercontent.com/Alishahryar1/free-claude-code/main/scripts/install.ps1`
- 本機留存副本：`install.ps1.review`（2313 行，86235 bytes）
- SHA-256：`1A3163B95F9600CF721C11CE830C3430F1EBE0F09887A010A1F40EEE062850B7`
- 審查時 `main` commit：`c75de5aef096828c8f7bf93b3155c9942cb279a0`
- 審查日期：2026-12-11（統帥核准先審，未執行腳本）

## 結論：有條件不通過（不可原樣 irm|iex）

主腳本本身有紀律（步驟報告、日誌、DryRun、無登錄鍵常駐），但有三個阻擋項：第 1 項會動到現行 OpenCode 平台，第 2、3 項是其設計內含的遠端執行鏈。

### 阻擋項 1（最重要）：OpenCode 自動選入並升級至 v2
- 本機既有 OpenCode CLI 為 **1.19.4**（WinGet 路徑）。
- 腳本 `Read-CodingAgentSelection`（約行 326-328）：找到既有 agent 時直接回傳 true、不詢問。
- `Ensure-OpenCode`（約行 1198-1254）：v1 >= 1.19.0 時執行 `opencode upgrade --major` 升至 v2，且驗證失敗即拋錯。
- 影響：直接跑 FCC 安裝會連帶升級我們的正式平台 B（OpenCode），屬未核准的連帶變更，監工必須先裁示或以隔離方式避開（見試裝協議）。

### 阻擋項 2：主腳本不是最終執行碼（自我分派到 release 腳本）
- 非 DryRun 時，`main` 腳本會呼叫 `Invoke-SelectedReleaseInstaller`（約行 2089-2125）：先查 GitHub `releases/latest`，驗證 tag 格式後，從網路下載該 tag 的 `install.ps1` 以 scriptblock 執行；並下載該 tag 的 `pyproject.toml` 解析 Python/uv 需求。
- 意義：本次審查的 `main` 版不是實際會跑的那份。試裝前必須先下載「將被執行的 tag 版腳本＋pyproject」留存算雜湊、diff 審查後鎖定版本（`FCC_INSTALL_VERSION`）。

### 阻擋項 3：傳遞性遠端腳本執行鏈
- `Invoke-DownloadedPowerShellInstaller`（約行 572-620）：以 `irm` 下載文字後 `[scriptblock]::Create` 在記憶體執行（等同 `irm | iex`），無暫存檔、不繞 ExecutionPolicy。
- 最小選擇（只選 Claude Code）仍會觸及：uv 官方安裝腳本（僅當本機 uv 不符需求；本機 uv 0.12.5 已在 hermes\bin，likely reused，待 tag 需求確認）、Claude 官方安裝腳本 `https://claude.ai/install.ps1`（本機無 `claude` 指令，選 Claude 必觸發此鏈，且為即時抓取、無鎖版）。
- FCC 本體以 `uv tool install --refresh-package free-claude-code==<版本> --python cpython-<tag 需求>` 從 PyPI 安裝到使用者 uv tool 環境。

## 通過面（做得好的部分）

- 無登錄鍵 Run、排程工作、系統服務常駐：關鍵字搜尋（Run、Startup、schtasks、Register-ScheduledTask、SetEnvironmentVariable）零命中。
- 常駐手段僅兩項桌面/開始選單捷徑指向 `fcc-desktop`（手動啟動才跑），及 `uv tool update-shell` 寫入使用者 PATH。
- 安裝日誌寫至 `%USERPROFILE%\.fcc\logs\install-*.log`；步驟化報告（Preflight／uv／各 agent／FCC package／PATH／驗證／桌面整合）；支援 `-DryRun` 與 Ctrl+C 取消。
- 防呆：FCC 程序運行中拒裝、15 個 fcc 指令必須解析到 uv tool bin 才算成功、tag 格式驗證、工具鏈需求嚴格解析、RTK zip 有 SHA-256 釘版（本次試裝會拒選 RTK，該鏈不觸發）。
- 互動選單：未安裝的 agent 逐一詢問，RTK+Headroom 預設 No；但已安裝者自動選入（OpenCode 陷阱即源於此，見阻擋項 1）。

## 最小試裝情境（假設監工核准執行）

1. 先下載將執行的 tag 版 `install.ps1` 與 `pyproject.toml`，算雜湊並與本報告 diff，鎖定版本。
2. 以獨立 PowerShell 工作階段執行，工作階段 PATH 先移除 OpenCode 的 WinGet 目錄並驗證 `Get-Command opencode` 失敗，使安裝器「找不到」OpenCode 而可拒選（此路徑需現場驗證，不符即中止）；或改用完全隔離的使用者環境。
3. 選項：Claude Code = Yes；Codex、Pi、OpenCode、Cline、Hermes、DeepSeek、Grok、Muse、Aider、Antigravity = No；RTK+Headroom = No；不帶 `-VoiceLocal`。
4. 執行後驗收：15 個 fcc 指令位置、桌面捷徑、`.fcc\logs`、uv tool 清單；再以本機 Ollama 單後端（`fcc-coder-32k`）在沙盒假 repo 實測 `/model` 與工具呼叫，並由檢查腳本獨立判定。
5. 回滾：`uv tool uninstall free-claude-code`、刪除桌面捷徑與 `~/.fcc`、移除 uv 新增 PATH 項；Claude Code CLI 本體如何移除以其官方安裝器留下的安裝清單為準（試裝前先盤點）。

## 監工裁示需求

1. 是否接受以「工作階段 PATH 移除 OpenCode」方式避開升級陷阱，或要求完全隔離環境？
2. 是否同意鎖定一個 release tag（先抓 tag 版腳本審查後再談執行）？
3. Claude 官方安裝腳本的即時抓取鏈是否接受（其雜湊會在試裝當下記錄，但無法預先釘版）？

在以上裁示前，本腳本維持「只審不跑」狀態。
