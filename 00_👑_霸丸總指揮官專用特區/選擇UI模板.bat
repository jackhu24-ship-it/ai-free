& {
    $targetDir = "G:\我的雲端硬碟\260803_opencode\03_研發專區\PHANTOM_GRID_Aria_Titan"
    $batPath = Join-Path$targetDir "選擇UI模板.bat"

    # 打造 100% 純原生 CMD 邏輯選單 (無 PowerShell 依賴，零閃退死穴)
    $pureBatContent = @'
@echo off
chcp 65001 >nul
title PHANToM GRID :: UI TEMPLATE SELECTOR
color 0B
cd /d "%~dp0"

:MENU
cls
echo ========================================================================================================
echo  👑 PHANToM GRID :: ARIA-TITAN 主頁 TUI 終端視覺模板統帥選單
echo ========================================================================================================
echo.
echo   [1] 華爾街暗夜泰坦 (Wall Street Dark Titan)   --^> 經典三欄機構量化流 (32% ^| 36% ^| 32%) [推薦首選]
echo   [2] 賽博指揮控制台 (Cyber Command Nexus)       --^> 上下雙層 HUD 作戰總部 (四專家負載條 + 工具匯流排)
echo   [3] 極客工程師雙軌 (Hacker Dual-Engine)       --^> IDE 代碼視窗居中 (55% 代碼區 + 靜態 AST 審計)
echo   [4] 四象限防禦堡壘 (Quadratic Citadel)         --^> 2x2 絕對對稱抗脆弱矩陣 (調研/量化/代碼/交付)
echo   [5] 全景沉浸駕駛艙 (Panoramic Cockpit)        --^> 全寬大走勢圖發表會大盤 (92% 極致滿版點陣走勢)
echo.
echo ========================================================================================================
set /p choice="🎖️ 請統帥輸入數字 [1-5] 拍板選定模板: "

if "%choice%"=="1" goto SEL1
if "%choice%"=="2" goto SEL2
if "%choice%"=="3" goto SEL3
if "%choice%"=="4" goto SEL4
if "%choice%"=="5" goto SEL5

echo.
echo ⚠️ 輸入無效，請輸入 1 至 5 之數字！
timeout /t 2 >nul
goto MENU

:SEL1
set "TNAME=TEMPLATE_01_WallStreet_Dark_Titan.md"
goto SAVE
:SEL2
set "TNAME=TEMPLATE_02_Cyber_Command_Nexus.md"
goto SAVE
:SEL3
set "TNAME=TEMPLATE_03_Hacker_Dual_Engine.md"
goto SAVE
:SEL4
set "TNAME=TEMPLATE_04_Quadratic_Citadel.md"
goto SAVE
:SEL5
set "TNAME=TEMPLATE_05_Panoramic_Cockpit.md"
goto SAVE

:SAVE
echo %TNAME%> "%~dp0selected_ui_template.txt"
echo.
echo ========================================================================================================
echo  🏆 [統帥拍板成功] 已正式欽點模板 [%choice%]: %TNAME%！
echo    設定已固化至: %~dp0selected_ui_template.txt
echo    -^> 系統全自動切換至【路線第二站：實車中樞分流調度器總裝 (PG-MOD-14-ORCH)】！
echo ========================================================================================================
echo.
echo 請按任意鍵退出...
pause >nul
'@

    [System.IO.File]::WriteAllText($batPath,$pureBatContent, [System.Text.Encoding]::UTF8)

    Write-Host "`n🏆 [ 純 CMD 原生防閃退 BAT 重新落盤完畢！]" -ForegroundColor Green
    Write-Host "   實體位置: $batPath" -ForegroundColor Cyan
    Write-Host "   -> 這次拔除了所有 PowerShell 連鎖死穴，純原生 cmd 視窗保證常駐！`n" -ForegroundColor Yellow
}