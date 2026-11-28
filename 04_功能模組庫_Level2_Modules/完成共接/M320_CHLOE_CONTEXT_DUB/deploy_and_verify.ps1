# M320 deploy and verify. ASCII-only on purpose (Windows PowerShell 5 misreads non-BOM UTF-8 with CJK).
# Usage: powershell -ExecutionPolicy Bypass -File deploy_and_verify.ps1
$ErrorActionPreference = "Stop"
$Base = $PSScriptRoot
$failed = @()

foreach ($d in "docs","diagrams","src\kernels","src\engine","tests","assets\audit_receipts") {
    New-Item -ItemType Directory -Force -Path (Join-Path $Base $d) | Out-Null
}

Write-Host "== dependency check =="
$py = "import sys,importlib`nmiss=[m for m in ('numpy','soundfile','PIL') if importlib.util.find_spec(m) is None]`nprint(','.join(miss)); sys.exit(1 if miss else 0)"
$missing = & python -c $py
if ($LASTEXITCODE -ne 0) { Write-Host "missing required packages: $missing  (pip install -r requirements.txt)" -ForegroundColor Red; exit 2 }

Write-Host "== tests =="
Push-Location $Base
foreach ($t in "tests\test_closure.py","tests\test_ss_closure.py","tests\test_ss_plus.py","tests\test_omega_bridge.py","tests\run_test_task.py") {
    & python $t
    if ($LASTEXITCODE -ne 0) { $failed += $t }
}
Pop-Location

Write-Host "== cover image check =="
$cover = Join-Path $Base "assets\cover_image.png"
if (-not (Test-Path $cover)) { $failed += "assets\cover_image.png missing" }
else {
    $size = & python -c "from PIL import Image; import sys; im=Image.open(sys.argv[1]); print(im.size[0], im.size[1])" $cover
    if ($size.Trim() -ne "1920 1080") { $failed += "cover_image.png is $size, expected 1920 1080" }
}

Write-Host "== optional backends (informational) =="
try { $null = Invoke-WebRequest "http://127.0.0.1:11434/api/tags" -TimeoutSec 2 -UseBasicParsing; Write-Host "ollama: reachable" }
catch { Write-Host "ollama: not reachable (shadow critic unavailable)" }

if ($failed.Count -eq 0) { Write-Host "ALL CHECKS PASSED (software gates only; see README for unverified model backends)" -ForegroundColor Green; exit 0 }
Write-Host ("FAILED: " + ($failed -join "; ")) -ForegroundColor Red
exit 1
