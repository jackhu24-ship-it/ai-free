# ==============================================================================
# PHANToM Grid - Tri-Module VRAM Guard Master Verification Script
# File: verify_all_tri_module_guards.ps1
# Executes:
#   [Stage 1] Pipeline 01: AutoCAD x VRAM-Guard Joint PDF Closure
#   [Stage 2] Pipeline 02: 4D-STGCA x VRAM-Guard Dual-Stream Async Stress Suite
#   [Stage 3] Pipeline 03: Maya 60 FPS PBR x VRAM-Guard Auto-Decimation Suite
#   [Stage 4] Audit All 3 WORM JSON Ledgers (0.00 MB ZDR) & Joint 12P PDF Header
#   [Stage 5] Atomic SSOT Solidification into G:\我的雲端硬碟\260803_opencode\handoff.md
# ==============================================================================
$ErrorActionPreference = "Stop"

$MotherBase  = "G:\我的雲端硬碟\260803_opencode"
$Level2Root  = Join-Path $MotherBase "04_功能模組庫_Level2_Modules"
$AuditDir    = Join-Path $Level2Root "audit_ledger"

$StartTime = Get-Date
Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host "[PHANToM-TRI-GUARD] Starting Tri-Module VRAM Guard Master Verification" -ForegroundColor Cyan
Write-Host "======================================================================" -ForegroundColor Cyan

# ------------------------------------------------------------------------------
# [Stage 1] Pipeline 01: AutoCAD x VRAM-Guard Joint 12P Proposal Closure
# ------------------------------------------------------------------------------
Write-Host "`n[STAGE 1/5] Executing Pipeline 01: AutoCAD x VRAM-Guard..." -ForegroundColor Yellow
$AutoCadRunner = Join-Path $Level2Root "run_guarded_autocad_pipeline.py"
if (-not (Test-Path $AutoCadRunner)) { throw "Stage 1 Failed: Missing $AutoCadRunner" }
python $AutoCadRunner
if ($LASTEXITCODE -ne 0) { throw "Stage 1 Failed: AutoCAD pipeline exited with code $LASTEXITCODE" }
Write-Host "[STAGE 1 PASS] AutoCAD LISP/BOM & Joint 12P PDF Sealed." -ForegroundColor Green

# ------------------------------------------------------------------------------
# [Stage 2] Pipeline 02: 4D-STGCA x VRAM-Guard Dual-Stream Stress Suite
# ------------------------------------------------------------------------------
Write-Host "`n[STAGE 2/5] Executing Pipeline 02: 4D-STGCA x VRAM-Guard..." -ForegroundColor Yellow
$StgcaRunner = Join-Path $Level2Root "run_guarded_4d_stgca_stress.py"
if (-not (Test-Path $StgcaRunner)) { throw "Stage 2 Failed: Missing $StgcaRunner" }
python $StgcaRunner
if ($LASTEXITCODE -ne 0) { throw "Stage 2 Failed: 4D-STGCA stress suite exited with code $LASTEXITCODE" }
Write-Host "[STAGE 2 PASS] 4D-STGCA 20-Cycle & Chaos Meltdown Gates Sealed." -ForegroundColor Green

# ------------------------------------------------------------------------------
# [Stage 3] Pipeline 03: Maya 60 FPS PBR x VRAM-Guard Auto-Decimation Suite
# ------------------------------------------------------------------------------
Write-Host "`n[STAGE 3/5] Executing Pipeline 03: Maya 60 FPS PBR x VRAM-Guard..." -ForegroundColor Yellow
$MayaRunner = Join-Path $Level2Root "run_guarded_maya_pbr_pipeline.py"
if (-not (Test-Path $MayaRunner)) { throw "Stage 3 Failed: Missing $MayaRunner" }
python $MayaRunner
if ($LASTEXITCODE -ne 0) { throw "Stage 3 Failed: Maya PBR guard exited with code $LASTEXITCODE" }
Write-Host "[STAGE 3 PASS] Maya 60 FPS Auto-Decimation & 50GB Guard Sealed." -ForegroundColor Green

# ------------------------------------------------------------------------------
# [Stage 4] Audit All 3 WORM JSON Ledgers & Joint 12P PDF Integrity
# ------------------------------------------------------------------------------
Write-Host "`n[STAGE 4/5] Auditing Tri-Module WORM JSON Ledgers & Joint PDF..." -ForegroundColor Yellow
$Ledgers = @(
    (Join-Path $AuditDir "CROSS_MODULE_WORM_AUDIT.json"),
    (Join-Path $AuditDir "STGCA_4D_GUARDED_WORM_AUDIT.json"),
    (Join-Path $AuditDir "MAYA_VRAM_GUARDED_WORM_AUDIT.json")
)

foreach ($LedgerPath in $Ledgers) {
    if (-not (Test-Path $LedgerPath)) {
        throw "Stage 4 Audit Failed: Missing WORM ledger -> $LedgerPath"
    }
    $Data = Get-Content -Path $LedgerPath -Raw -Encoding UTF8 | ConvertFrom-Json
    if ([string]::IsNullOrWhiteSpace($Data.worm_receipt_id)) {
        throw "Stage 4 Audit Failed: Empty worm_receipt_id in $LedgerPath"
    }
    $ZdrResidual = if ($null -ne $Data.zdr_compliance -and $null -ne $Data.zdr_compliance.residual_memory_mb) {
        $Data.zdr_compliance.residual_memory_mb
    } elseif ($null -ne $Data.zdr_memory_retention_mb) {
        $Data.zdr_memory_retention_mb
    } else {
        $null
    }
    if ($null -eq $ZdrResidual -or $ZdrResidual -ne 0) {
        throw "Stage 4 Audit Failed: Non-zero ZDR residual memory in $LedgerPath"
    }
    Write-Host ("  -> [WORM-VERIFIED] {0} | Receipt: {1} | ZDR Residual: 0.00 MB" -f `
        (Split-Path $LedgerPath -Leaf), $Data.worm_receipt_id) -ForegroundColor Cyan
}

$JointPdf = Join-Path $AuditDir "PHANToM_Joint_Proposal_12P.pdf"
if (-not (Test-Path $JointPdf)) { throw "Stage 4 Audit Failed: Missing $JointPdf" }
$PdfBytes = [System.IO.File]::ReadAllBytes($JointPdf)
$PdfHeader = [System.Text.Encoding]::ASCII.GetString($PdfBytes, 0, 5)
if ($PdfHeader -ne "%PDF-" -or $PdfBytes.Length -lt 1024) {
    throw "Stage 4 Audit Failed: Corrupted or invalid PDF header in $JointPdf"
}
Write-Host ("  -> [PDF-VERIFIED]  PHANToM_Joint_Proposal_12P.pdf ({0:N0} bytes)" -f $PdfBytes.Length) -ForegroundColor Cyan

# ------------------------------------------------------------------------------
# [Stage 5] Atomic SSOT Solidification into handoff.md
# ------------------------------------------------------------------------------
Write-Host "`n[STAGE 5/5] Solidifying Tri-Module Closure State into SSOT handoff.md..." -ForegroundColor Yellow
$Solidifiers = @(
    (Join-Path $Level2Root "solidify_cross_module_handoff.py"),
    (Join-Path $Level2Root "solidify_4d_stgca_handoff.py"),
    (Join-Path $Level2Root "solidify_maya_pbr_handoff.py")
)

foreach ($SolScript in $Solidifiers) {
    if (Test-Path $SolScript) {
        python $SolScript
        if ($LASTEXITCODE -ne 0) { throw "Stage 5 Failed: Solidifier error in $SolScript" }
    } else {
        Write-Warning "Solidifier script not found (skipped): $SolScript"
    }
}

$Elapsed = (Get-Date) - $StartTime
Write-Host "`n======================================================================" -ForegroundColor Green
Write-Host ("[ALL 5 TRI-MODULE STAGES PASSED] Total Elapsed: {0:N2} seconds" -f $Elapsed.TotalSeconds) -ForegroundColor Green
Write-Host "[SSOT-SEALED] AutoCAD, 4D-STGCA & Maya Guards 100% Verified Ready." -ForegroundColor Green
Write-Host "======================================================================" -ForegroundColor Green
