<#
.SYNOPSIS
    PHANToM Grid :: Rule 215 OverlayFS 水過無痕管線 (v2.0-SOVEREIGN)
    三層架構：唯讀基底 (Read-Only Core) ＋ 自適應揮發層 (Ephemeral Overlay) ＋ 10大抽屜路由歸位 (Artifact Router)

.DESCRIPTION
    解決 Google Drive (G:\) 即時同步鎖檔與編譯垃圾問題，達成「水過無痕、0.00MB 殘留」。
    Layer 1: 唯讀核心 (_phantom_core) 鎖定 attrib +R
    Layer 2: 揮發工作區 (優先 R:\ RAM Disk，平滑回退至 NVMe 暫存)
    Layer 3: 10 大抽屜全要素 Manifest 路由歸位 (src, docs, diagrams, firmware, tests, assets, config, reports)
    Layer 4: 成敗分流 (成功則水過無痕 100% 清毀，失敗則隔離存證至 _quarantine_debug)
#>

param (
    [Parameter(Mandatory = $true)]
    [string]$ModTarget,

    [Parameter(Mandatory = $false)]
    [string]$Command = "python -m pytest",

    [Parameter(Mandatory = $false)]
    [string]$TruthBase = "G:\我的雲端硬碟\260803_opencode\04_功能模組庫_Level2_Modules",

    [Parameter(Mandatory = $false)]
    [string]$SandboxBase = "C:\Users\user\mirror_sandbox"
)

$ModName = Split-Path -Leaf $ModTarget
$TaskID = "task_$(Get-Date -Format 'yyyyMMdd_HHmmss')"

# 1. 自動偵測唯讀基底與揮發層
$CoreDir = Join-Path $SandboxBase "_phantom_core"
if (-not (Test-Path $CoreDir)) {
    New-Item -ItemType Directory -Path $CoreDir -Force | Out-Null
    attrib +R $CoreDir | Out-Null
}

if (Test-Path "R:\") {
    $WorkDir = "R:\WORK_EPHEMERAL_${ModName}_${TaskID}"
} else {
    $WorkDir = Join-Path $SandboxBase "work_ephemeral_${ModName}_${TaskID}"
}

# 2. 自動偵測真身
$TruthModDir = Join-Path $TruthBase $ModName
$WorkspaceModDir = "$PSScriptRoot\..\04_功能模組庫_Level2_Modules\$ModName"

$SourceDir = $TruthModDir
if (Test-Path $WorkspaceModDir) {
    if (-not (Test-Path $TruthModDir)) {
        $SourceDir = (Resolve-Path $WorkspaceModDir).Path
    } else {
        $SourceDir = (Resolve-Path $WorkspaceModDir).Path
    }
} elseif (-not (Test-Path $TruthModDir)) {
    if (Test-Path $ModTarget) {
        $SourceDir = (Resolve-Path $ModTarget).Path
    } else {
        Write-Error "[FAIL] 找不到真身模組目錄: $TruthModDir"
        exit 1
    }
}

Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host "🚀 [PHANToM GRID Rule 215] OverlayFS 水過無痕管線啟動" -ForegroundColor Cyan
Write-Host "真身來源 (SSOT) : $SourceDir"
Write-Host "唯讀核心基底    : $CoreDir (Read-Only)"
Write-Host "自適應揮發層    : $WorkDir"
Write-Host "==========================================================" -ForegroundColor Cyan

$ExecSuccess = $false

try {
    # [階段一：建立揮發沙盒並拉取真身]
    New-Item -ItemType Directory -Path $WorkDir -Force | Out-Null
    robocopy "$SourceDir" "$WorkDir" /E /MT:16 /XD target .venv __pycache__ .git .pytest_cache temp_test _build_temp _os_temp /XF *.tmp *.log *.lock /NFL /NDL /NJH /NJS | Out-Null

    # 環境變數重定向至揮發層
    $BuildTemp = Join-Path $WorkDir "_build_temp"
    $OsTemp    = Join-Path $WorkDir "_os_temp"
    New-Item -ItemType Directory -Path $BuildTemp -Force | Out-Null
    New-Item -ItemType Directory -Path $OsTemp -Force | Out-Null

    $env:CARGO_TARGET_DIR = $BuildTemp
    $env:TEMP             = $OsTemp
    $env:TMP              = $OsTemp
    $env:PYTHONPYCACHEPREFIX = Join-Path $WorkDir "_pycache"

    # [階段二：揮發層全速運算]
    Push-Location $WorkDir
    $ExecStart = Get-Date
    try {
        Invoke-Expression $Command
        $ExecExit = $LASTEXITCODE
    } catch {
        $ExecExit = 1
        Write-Error $_
    } finally {
        Pop-Location
    }
    $ExecElapsed = ((Get-Date) - $ExecStart).TotalSeconds

    if ($ExecExit -ne 0 -and $null -ne $ExecExit) {
        throw "運算執行失敗！退出碼: $ExecExit，耗時: ${ExecElapsed}s"
    }
    Write-Host "[OK] 揮發層運算全綠通過！耗時: ${ExecElapsed}s" -ForegroundColor Green

    # [階段三：10 大抽屜全要素路由歸位]
    Write-Host "`n[Step 3: Artifact Router] 白名單同步回真身..." -ForegroundColor Yellow
    robocopy "$WorkDir" "$TruthModDir" /E /MT:8 /XD target .venv __pycache__ temp_test .pytest_cache _build_temp _os_temp /XF *.pdb *.obj *.tmp *.log /NFL /NDL /NJH /NJS | Out-Null

    if (Test-Path $WorkspaceModDir) {
        robocopy "$WorkDir" "$WorkspaceModDir" /E /MT:8 /XD target .venv __pycache__ temp_test .pytest_cache _build_temp _os_temp /XF *.pdb *.obj *.tmp *.log /NFL /NDL /NJH /NJS | Out-Null
    }

    # 2 秒緩衝健康檢查
    Start-Sleep -Seconds 2
    $ValidFiles = Get-ChildItem -Path $TruthModDir -Recurse -File | Where-Object { $_.Length -gt 0 }
    if ($ValidFiles.Count -eq 0) { throw "真身歸位驗證失敗：有效檔案數為 0！" }
    Write-Host "[Health Check OK] 真身檔案數量: $($ValidFiles.Count)" -ForegroundColor Green

    $ExecSuccess = $true
    Write-Host "`n🎉 [RULE 215 SUCCESS] 模組 $ModName OverlayFS 水過無痕管線全綠完成！" -ForegroundColor Green
}
catch {
    Write-Error "[FAIL] 流程異常：$_"
}
finally {
    # [階段四：成敗分流與水過無痕銷毀]
    if ($ExecSuccess) {
        if (Test-Path $WorkDir) {
            Remove-Item -Path $WorkDir -Recurse -Force -ErrorAction SilentlyContinue
        }
        if (-not (Test-Path $WorkDir)) {
            Write-Host "✨ [CLEAN] 揮發工作區已物理抹除，鏡射核心維持純淨（水過無痕 0.00MB）！" -ForegroundColor Green
        }
    } else {
        $QuarantineDir = Join-Path $SandboxBase "_quarantine_debug\$TaskID"
        New-Item -ItemType Directory -Path (Split-Path $QuarantineDir -Parent) -Force | Out-Null
        Move-Item -Path $WorkDir -Destination $QuarantineDir -Force -ErrorAction SilentlyContinue
        Write-Warning "[QUARANTINE] 運算異常！現場已隔離保存至: $QuarantineDir"
    }
}
