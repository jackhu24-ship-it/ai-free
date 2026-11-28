# -*- coding: utf-8 -*-
# ==============================================================================
# PHANToM GRID :: FULL TELEMETRY & CROSS-MODULE PIPELINE VERIFICATION SUITE
# Strict Stage 1 ~ Stage 5 Closed-Loop Master Assertion Suite
# Law-ENG-09 / Rule 65 / Rule 185 Compliant
# ==============================================================================

[CmdletBinding()]
param()

$ErrorActionPreference = "Continue"

Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host " PHANToM GRID // FULL TELEMETRY & CROSS-MODULE PIPELINE VERIFICATION " -ForegroundColor Cyan
Write-Host "======================================================================" -ForegroundColor Cyan

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
if (-not $ScriptDir) {
    $ScriptDir = "G:\我的雲端硬碟\260803_opencode\04_功能模組庫_Level2_Modules"
}

$GuardModDir = Join-Path $ScriptDir "MOD_TELEMETRY_VRAM_GUARD"
$AuditLedgerDir = Join-Path $ScriptDir "audit_ledger"

# Ensure Rust MinGW toolchain dlltool is in PATH
$selfContained = "C:\Users\user\.rustup\toolchains\stable-x86_64-pc-windows-gnu\lib\rustlib\x86_64-pc-windows-gnu\bin\self-contained"
if (Test-Path $selfContained) {
    $env:PATH = "$selfContained;$env:PATH"
}

# ------------------------------------------------------------------------------
# STAGE 1: RUST 8 GATES VERIFICATION
# ------------------------------------------------------------------------------
Write-Host "`n[STAGE-1 // RUST-GATES] Testing MOD_TELEMETRY_VRAM_GUARD (8 Gates)..." -ForegroundColor Yellow
Push-Location $GuardModDir
try {
    $testOutput = cmd /c "cargo test --test test_task_meltdown_zdr -- --nocapture 2>&1"
    Write-Host ($testOutput -join "`n")
    if ($LASTEXITCODE -ne 0 -or -not ($testOutput -match "8 passed; 0 failed")) {
        Write-Error "STAGE 1 FAILED: Cargo 8 gates did not pass all assertions!"
        exit 1
    }
    Write-Host "[STAGE-1 // PASS] All 8 Rust gates passed successfully!" -ForegroundColor Green
} finally {
    Pop-Location
}

# ------------------------------------------------------------------------------
# STAGE 2: STANDALONE DUAL PDF PIPELINE
# ------------------------------------------------------------------------------
Write-Host "`n[STAGE-2 // DUAL-PDF] Executing run_closed_loop_pipeline.py..." -ForegroundColor Yellow
Push-Location $GuardModDir
try {
    $stage2Proc = Start-Process -FilePath "python" -ArgumentList "run_closed_loop_pipeline.py" -Wait -NoNewWindow -PassThru
    if ($stage2Proc.ExitCode -ne 0) {
        Write-Error "STAGE 2 FAILED: run_closed_loop_pipeline.py exited with code $($stage2Proc.ExitCode)"
        exit 1
    }
    Write-Host "[STAGE-2 // PASS] Dual PDF pipeline (10P Deck + 12P Commercial Report) completed!" -ForegroundColor Green
} finally {
    Pop-Location
}

# ------------------------------------------------------------------------------
# STAGE 3: CROSS-MODULE AUTOCAD x VRAM-GUARD JOINT PIPELINE
# ------------------------------------------------------------------------------
Write-Host "`n[STAGE-3 // CROSS-MODULE] Executing run_guarded_autocad_pipeline.py..." -ForegroundColor Yellow
Push-Location $ScriptDir
try {
    $stage3Proc = Start-Process -FilePath "python" -ArgumentList "run_guarded_autocad_pipeline.py" -Wait -NoNewWindow -PassThru
    if ($stage3Proc.ExitCode -ne 0) {
        Write-Error "STAGE 3 FAILED: run_guarded_autocad_pipeline.py exited with code $($stage3Proc.ExitCode)"
        exit 1
    }
    Write-Host "[STAGE-3 // PASS] Cross-module AutoCAD x VRAM Guard joint pipeline passed!" -ForegroundColor Green
} finally {
    Pop-Location
}

# ------------------------------------------------------------------------------
# STAGE 4: THREE PDF BINARY AUDIT & ASSERTION
# ------------------------------------------------------------------------------
Write-Host "`n[STAGE-4 // BINARY-ASSERTION] Auditing 3 Produced PDFs..." -ForegroundColor Yellow

$TargetPdfs = @(
    (Join-Path $GuardModDir "output_artifacts\PHANToM_Grid_10P_Hackathon_Deck.pdf"),
    (Join-Path $GuardModDir "output_artifacts\PHANToM_Grid_12P_Commercial_Report.pdf"),
    (Join-Path $AuditLedgerDir "PHANToM_Joint_Proposal_12P.pdf")
)

foreach ($pdf in $TargetPdfs) {
    if (-not (Test-Path $pdf)) {
        Write-Error "STAGE 4 FAILED: Target PDF does not exist: $pdf"
        exit 1
    }

    $item = Get-Item $pdf
    if ($item.Length -le 1024) {
        Write-Error "STAGE 4 FAILED: Target PDF is too small ($($item.Length) bytes <= 1,024): $pdf"
        exit 1
    }

    $fileStream = [System.IO.File]::OpenRead($pdf)
    $magicBuffer = New-Object byte[] 5
    $bytesRead = $fileStream.Read($magicBuffer, 0, 5)
    $fileStream.Close()

    $header = [System.Text.Encoding]::ASCII.GetString($magicBuffer)
    if ($header -ne "%PDF-") {
        Write-Error "STAGE 4 FAILED: Invalid PDF magic header ('$header' != '%PDF-'): $pdf"
        exit 1
    }

    $fileName = Split-Path -Leaf $pdf
    Write-Host "  [PDF-PASS] $fileName | Length: $($item.Length.ToString('N0')) bytes | Header: $header | VALID" -ForegroundColor Green
}
Write-Host "[STAGE-4 // PASS] All 3 PDFs verified with valid size and %PDF- binary headers!" -ForegroundColor Green

# ------------------------------------------------------------------------------
# STAGE 5: SSOT MASTER HANDOFF SOLIDIFICATION
# ------------------------------------------------------------------------------
Write-Host "`n[STAGE-5 // SSOT-SOLIDIFY] Executing solidify_cross_module_handoff.py..." -ForegroundColor Yellow
Push-Location $ScriptDir
try {
    $stage5Proc = Start-Process -FilePath "python" -ArgumentList "solidify_cross_module_handoff.py" -Wait -NoNewWindow -PassThru
    if ($stage5Proc.ExitCode -ne 0) {
        Write-Error "STAGE 5 FAILED: solidify_cross_module_handoff.py exited with code $($stage5Proc.ExitCode)"
        exit 1
    }
    Write-Host "[STAGE-5 // PASS] SSOT Master Handoff Solidification verified!" -ForegroundColor Green
} finally {
    Pop-Location
}

Write-Host "`n======================================================================" -ForegroundColor Cyan
Write-Host " [ALL-STAGES-COMPLETE] STAGES 1~5 100% VERIFIED & PRODUCTION SEALED!  " -ForegroundColor Cyan
Write-Host "======================================================================" -ForegroundColor Cyan
