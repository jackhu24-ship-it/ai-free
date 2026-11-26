<#
.SYNOPSIS
    PHANToM Grid Windows 開機自動掛載 RAM Disk (R:\) ✕ 唯讀核心配置腳本
.DESCRIPTION
    使用開源工具 ImDisk Toolkit 建立 8GB 記憶體虛擬磁碟 (R:\)，達成零 SSD 磨損與極限 I/O 吞吐。
    同時自動配置 Task Scheduler 開機自動掛載與唯讀核心目錄鎖定。
#>

[CmdletBinding()]
param(
    [int]$SizeMB = 8192,
    [string]$DriveLetter = "R:",
    [string]$VolumeLabel = "PHANTOM_RAM"
)

$ErrorActionPreference = "Stop"

Write-Host "=======================================================" -ForegroundColor Cyan
Write-Host "🚀 [PHANTOM GRID] ImDisk RAM Disk (R:\) 自動化配置管線" -ForegroundColor Cyan
Write-Host "=======================================================" -ForegroundColor Cyan

# 1. 檢查是否具備系統管理員身分
$isAdmin = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
if (-not $isAdmin) {
    Write-Warning "⚠️ 本腳本需要系統管理員權限以註冊系統開機排程與掛載磁碟。"
    Write-Host "請右鍵點選此腳本選擇「以系統管理員身分執行」，或以 Admin 開啟 PowerShell。" -ForegroundColor Yellow
}

# 2. 探測 imdisk.exe 是否安裝
$imdiskPath = (Get-Command "imdisk.exe" -ErrorAction SilentlyContinue)?.Source
if (-not $imdiskPath) {
    $candidates = @(
        "$env:SystemRoot\System32\imdisk.exe",
        "$env:ProgramFiles\ImDisk\imdisk.exe",
        "$env:LOCALAPPDATA\Microsoft\WinGet\Links\imdisk.exe"
    )
    foreach ($cand in $candidates) {
        if (Test-Path $cand) {
            $imdiskPath = $cand
            break
        }
    }
}

if (-not $imdiskPath) {
    Write-Host "[INFO] 系統尚未偵測到 ImDisk Toolkit。" -ForegroundColor Yellow
    Write-Host "推薦安裝方式 (WinGet 一鍵安裝):" -ForegroundColor Green
    Write-Host "  winget install -e --id LTR-Data.ImDiskToolkit" -ForegroundColor White
    Write-Host "`n安裝完成後重新執行此腳本即可自動掛載！" -ForegroundColor Cyan
    Write-Host "提示：若無 RAM Disk，phantom_sandbox_runner 會自動平滑回退至本地 NVMe 高速沙盒，系統永不中斷。" -ForegroundColor Gray
    exit 0
}

Write-Host "✅ 偵測到 ImDisk 引擎: $imdiskPath" -ForegroundColor Green

# 3. 檢查 R:\ 是否已存在
if (Test-Path $DriveLetter) {
    Write-Host "✅ 磁碟機 $DriveLetter 已經在線！" -ForegroundColor Green
    Get-Volume -DriveLetter ($DriveLetter.TrimEnd(':')) | Format-Table -AutoSize
} else {
    Write-Host "⚡ 正在即時掛載 ${SizeMB}MB RAM Disk 至 $DriveLetter ..." -ForegroundColor Cyan
    $mountArgs = "-a -s ${SizeMB}M -m $DriveLetter -p `"/fs:ntfs /q /y /v:$VolumeLabel`""
    Start-Process -FilePath $imdiskPath -ArgumentList $mountArgs -Wait -NoNewWindow
    Start-Sleep -Seconds 2

    if (Test-Path $DriveLetter) {
        Write-Host "🎉 RAM Disk 掛載成功: $DriveLetter (標籤: $VolumeLabel)" -ForegroundColor Green
    } else {
        Write-Error "掛載失敗，請確認磁區代號 $DriveLetter 未被其他裝置佔用。"
    }
}

# 4. 註冊 Windows 開機自動掛載排程 (若為 Admin)
if ($isAdmin) {
    $TaskName = "PHANTOM_Mount_RAMDisk_R"
    $ActionArgs = "-a -s ${SizeMB}M -m $DriveLetter -p `"/fs:ntfs /q /y /v:$VolumeLabel`""
    
    $Action = New-ScheduledTaskAction -Execute $imdiskPath -Argument $ActionArgs
    $Trigger = New-ScheduledTaskTrigger -AtStartup
    $Principal = New-ScheduledTaskPrincipal -UserId "NT AUTHORITY\SYSTEM" -LogonType ServiceAccount -RunLevel Highest

    Register-ScheduledTask -TaskName $TaskName -Action $Action -Trigger $Trigger -Principal $Principal -Description "開機自動掛載 ${SizeMB}MB RAM Disk 作為 PHANToM Grid 無痕運算沙盒" -Force | Out-Null
    Write-Host "✅ 系統開機排程已註冊: $TaskName (開機自動就緒)" -ForegroundColor Green
}

# 5. 配置唯讀鏡射核心目錄
$userHome = [Environment]::GetFolderPath("UserProfile")
$coreDir = Join-Path $userHome "mirror_sandbox\_phantom_core"
if (-not (Test-Path $coreDir)) {
    New-Item -ItemType Directory -Path $coreDir -Force | Out-Null
}

Write-Host "🔒 鎖定鏡射核心唯讀屬性 (attrib +R): $coreDir" -ForegroundColor Cyan
attrib +R "$coreDir" /D | Out-Null

Write-Host "=======================================================" -ForegroundColor Green
Write-Host "🎉 [ALL GREEN] PHANToM Grid 記憶體無痕運算環境已全線就緒！" -ForegroundColor Green
Write-Host "=======================================================" -ForegroundColor Green
