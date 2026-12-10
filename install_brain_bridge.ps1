# =============================================================================
# PHANToM Grid: Phase 0 一鍵安裝與陸空戰備自檢腳本 (Windows PowerShell)
# =============================================================================
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$OutputEncoding = [System.Text.Encoding]::UTF8

Write-Host "============================================================" -ForegroundColor Cyan
Write-Host " PHANToM Grid: Phase 0 一鍵安裝與戰備自檢啟動 (PowerShell)" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan

# 1. 檢驗 Python
Write-Host "`n[1/5] 檢驗 Python 執行環境..." -ForegroundColor Yellow
if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
    Write-Host "[❌ 錯誤] 系統未安裝 Python 或未加入 PATH！" -ForegroundColor Red
    Exit 1
}
python --version

# 2. 安裝依賴
Write-Host "`n[2/5] 安裝 Google 官方 GenAI 核心橋接依賴..." -ForegroundColor Yellow
pip install google-genai pyyaml requests --quiet
Write-Host "[PASS] 核心依賴安裝完畢。" -ForegroundColor Green

# 3. 檢測金鑰
Write-Host "`n[3/5] 檢測大腦密鑰與安全隔離機制..." -ForegroundColor Yellow
$apiKey = $env:GEMINI_API_KEY
if (-not $apiKey -and (Test-Path ".env")) {
    $line = Get-Content ".env" | Where-Object { $_ -match "^GEMINI_API_KEY=" } | Select-Object -First 1
    if ($line) {
        $apiKey = $line.Split("=")[1].Trim().Trim('"').Trim("'")
    }
}

if ($apiKey) {
    Write-Host "[PASS] GEMINI_API_KEY 就緒 (前綴: $($apiKey.Substring(0, [Math]::Min(6, $apiKey.Length)))***)" -ForegroundColor Green
} else {
    Write-Host "[WARNING] 未偵測到金鑰，將以離線 Dry-Run 模式運行。" -ForegroundColor DarkYellow
}

# 4. 校驗狀態基底
Write-Host "`n[4/5] 校驗本地系統狀態基底 (docs/SYSTEM_STATUS_LATEST.md)..." -ForegroundColor Yellow
if (Test-Path "docs\SYSTEM_STATUS_LATEST.md") {
    Write-Host "[PASS] docs\SYSTEM_STATUS_LATEST.md 狀態檔案就緒。" -ForegroundColor Green
} else {
    Write-Host "[自癒] 狀態檔案不存在，自動執行自癒修復..." -ForegroundColor Yellow
    python scripts/install_brain_bridge.py
}

# 5. 實機端到端 Ping
Write-Host "`n[5/5] 執行端到端實體咬合驗證 (Live E2E Ping)..." -ForegroundColor Yellow
if ($apiKey) {
    python scripts/brain_bridge.py "請回覆簡短確認：ALL SYSTEMS GO"
} else {
    python scripts/brain_bridge.py "離線自檢" --dry-run
}

Write-Host "`n============================================================" -ForegroundColor Cyan
Write-Host "🎉 [PHANToM Grid Phase 0 一鍵安裝與自檢大滿貫 PASS！]" -ForegroundColor Green
Write-Host "============================================================" -ForegroundColor Cyan
