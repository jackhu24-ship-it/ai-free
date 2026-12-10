# ============================================================
# PHANTOM GRID - Buzz AI Provider 自動切換腳本
# 使用方式：
#   .\buzz-switch-provider.ps1 ollama     → 切換到本機 Ollama
#   .\buzz-switch-provider.ps1 cloud      → 切換到 Buzz 雲端
#   .\buzz-switch-provider.ps1 auto       → 自動偵測（建議）
#   .\buzz-switch-provider.ps1 save-cloud → 儲存目前 GUI 雲端設定
# ============================================================

param(
    [ValidateSet("ollama","cloud","auto","save-cloud")]
    [string]$Mode = "auto"
)

$ConfigPath  = "$env:APPDATA\xyz.block.buzz.app\agents\global-agent-config.json"
$BackupDir   = "$env:APPDATA\xyz.block.buzz.app\agents\provider-backups"
$OllamaConfig = "$BackupDir\ollama-config.json"
$CloudConfig  = "$BackupDir\cloud-config.json"

if (-not (Test-Path $BackupDir)) { New-Item -ItemType Directory -Path $BackupDir | Out-Null }

$ollamaJson = '{"env_vars":{"OPENAI_BASE_URL":"http://127.0.0.1:11434/v1","OPENAI_COMPAT_API_KEY":"ollama"},"provider":"openai-compat","model":"qwen2.5:3b","preferred_runtime":"buzz-agent"}'

function Set-OllamaMode {
    $ollamaJson | Set-Content -Path $ConfigPath -Encoding UTF8
    $ollamaJson | Set-Content -Path $OllamaConfig -Encoding UTF8
    Write-Host "OK Ollama mode: qwen2.5:3b @ http://127.0.0.1:11434/v1" -ForegroundColor Green
}

function Set-CloudMode {
    if (Test-Path $CloudConfig) {
        Copy-Item $CloudConfig $ConfigPath -Force
        Write-Host "OK Cloud mode: Buzz shared compute" -ForegroundColor Yellow
    } else {
        Write-Host "WARN: No cloud config saved yet!" -ForegroundColor Red
        Write-Host "  1. Go to Buzz > Set agent defaults > Buzz shared compute > Save" -ForegroundColor Red
        Write-Host "  2. Then run: .\buzz-switch-provider.ps1 save-cloud" -ForegroundColor Red
    }
}

function Save-CloudConfig {
    if (Test-Path $ConfigPath) {
        Copy-Item $ConfigPath $CloudConfig -Force
        Write-Host "OK Saved cloud config to: $CloudConfig" -ForegroundColor Green
    }
}

function Test-OllamaRunning {
    try { Invoke-WebRequest -Uri "http://127.0.0.1:11434/api/tags" -UseBasicParsing -TimeoutSec 2 -ErrorAction Stop; return $true }
    catch { return $false }
}

switch ($Mode) {
    "ollama"     { Set-OllamaMode }
    "cloud"      { Set-CloudMode }
    "save-cloud" { Save-CloudConfig }
    "auto" {
        Write-Host "Auto-detecting Ollama..." -ForegroundColor Cyan
        if (Test-OllamaRunning) { Set-OllamaMode } else { Set-CloudMode }
    }
}
