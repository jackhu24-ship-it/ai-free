# 1. 設定母庫 Level 2 模組根目錄路徑
$Level2Root = "G:\我的雲端硬碟\260803_opencode\04_功能模組庫_Level2_Modules"

# 2. 定義三份交付 PDF 與跨模組 WORM 總憑證路徑
$PdfList = @(
    (Join-Path $Level2Root "MOD_TELEMETRY_VRAM_GUARD\output_artifacts\PHANToM_Grid_10P_Hackathon_Deck.pdf"),
    (Join-Path $Level2Root "MOD_TELEMETRY_VRAM_GUARD\output_artifacts\PHANToM_Grid_12P_Commercial_Report.pdf"),
    (Join-Path $Level2Root "audit_ledger\PHANToM_Joint_Proposal_12P.pdf")
)
$WormAuditJson = Join-Path $Level2Root "audit_ledger\CROSS_MODULE_WORM_AUDIT.json"

# 3. 逐一檢查並呼叫系統預設 PDF 檢視器開啟
foreach ($Pdf in $PdfList) {
    if (Test-Path $Pdf) {
        Write-Host "[OPEN-PDF] Launching -> $(Split-Path $Pdf -Leaf)" -ForegroundColor Cyan
        Start-Process -FilePath $Pdf
    } else {
        Write-Warning "[MISSING-PDF] File not found -> $Pdf"
    }
}

# 4. 印出跨模組 WORM 審計總憑證完整內容
Write-Host "`n======================================================================" -ForegroundColor Green
Write-Host "[WORM-AUDIT-LEDGER] CROSS_MODULE_WORM_AUDIT.json" -ForegroundColor Green
Write-Host "======================================================================" -ForegroundColor Green
if (Test-Path $WormAuditJson) {
    Get-Content -Path $WormAuditJson -Encoding UTF8
} else {
    Write-Warning "[MISSING-JSON] Unified audit ledger not found -> $WormAuditJson"
}
