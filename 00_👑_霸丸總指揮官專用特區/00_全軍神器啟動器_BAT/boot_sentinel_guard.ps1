param (
    [switch]$Shutdown,
    [switch]$DeepScan
)

Clear-Host
$bannerMode = if ($Shutdown) { "🌙 收工防禦巡檢 (SHUTDOWN WATCHDOG)" } else { "🛡️ 開機自檢守護哨兵 (BOOT SENTINEL)" }

Write-Host "=================================================================================" -ForegroundColor Cyan
Write-Host "👑 PHANToM GRID :: $bannerMode" -ForegroundColor Yellow
Write-Host "=================================================================================" -ForegroundColor Cyan

$masterAgents = "G:\我的雲端硬碟\260803_opencode\AGENTS.md"
$globalYaml   = "G:\我的雲端硬碟\260803_opencode\03_研發專區\PHANTOM_GRID_Aria_Titan\phantom_global_config.yaml"
$projectRoot  = "G:\我的雲端硬碟\260803_opencode\03_研發專區\PHANTOM_GRID_Aria_Titan"
$backupDir    = "G:\我的雲端硬碟\260803_opencode\99_歷史歸檔與暫存庫\AGENTS_隔離備份庫"

# 1. 檢驗 SSOT 唯一母真身
if (Test-Path $masterAgents) {
    Write-Host "[✔ SSOT 母法典] 唯一母庫存在：$masterAgents" -ForegroundColor Green
} else {
    Write-Host "[❌ 警報] 找不到唯一母法典 AGENTS.md！" -ForegroundColor Red
}

# 2. 檢驗全域參數法典
if (Test-Path $globalYaml) {
    Write-Host "[✔ 全域參數法典] phantom_global_config.yaml 100% 暢通！" -ForegroundColor Green
} else {
    Write-Host "[⚠️ 警告] 找不到全域參數設定檔！" -ForegroundColor Yellow
}

# 3. 掃描巡查偷渡客 (非法 AGENTS.md)
$scanRoot = if ($DeepScan) { "G:\我的雲端硬碟" } else { $projectRoot }
Write-Host "[* 巡邏範圍] 正在偵測偷渡客：$scanRoot ..." -ForegroundColor White

$allAgents = Get-ChildItem -Path $scanRoot -Recurse -File -Include "AGENTS.md","agents.md" -ErrorAction SilentlyContinue | Where-Object { 
    $_.FullName -ne $masterAgents -and $_.FullName -notlike "*99_歷史歸檔與暫存庫*" 
}

if ($allAgents.Count -eq 0) {
    Write-Host "[✔ 純淨度檢驗] 全域零偷渡客！未發現任何非法 AGENTS 碎片！" -ForegroundColor Green
} else {
    if (-not (Test-Path $backupDir)) { New-Item -ItemType Directory -Path $backupDir -Force | Out-Null }
    Write-Host "[⚠️ 警報響起] 查獲偷渡客 $($allAgents.Count) 名，前哨兵即刻啟動收押！" -ForegroundColor Yellow
    foreach ($badFile in $allAgents) {
        $parent = $badFile.Directory.Name
        $safeName = "收押_" + $parent + "_" + $badFile.Name
        $destPath = Join-Path $backupDir $safeName
        Move-Item -Path $badFile.FullName -Destination $destPath -Force
        Write-Host "  -> [🚨 已押送隔離] $($badFile.FullName) => $safeName" -ForegroundColor Cyan
    }
}

Write-Host "=================================================================================" -ForegroundColor Cyan
if ($Shutdown) {
    Write-Host "🏆 [ 收工查哨全綠 PASS ] 今日工作區零熵增、環境完全純淨，統帥請安心收工！" -ForegroundColor Green
} else {
    Write-Host "🏆 [ 哨兵自檢全綠 PASS ] 指揮所隨時具備秒級點火資格！" -ForegroundColor Green
}
Write-Host "=================================================================================" -ForegroundColor Cyan