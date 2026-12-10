@echo off
chcp 65001 >nul
title PHANToM GRID :: UI TEMPLATE SELECTOR
color 0B
cd /d "%~dp0"

:MENU
cls
echo ========================================================================================================
echo  [PHANToM GRID] :: ARIA-TITAN 主頁 TUI 終端視覺模板統帥選單
echo ========================================================================================================
echo.
echo   [1] 華爾街暗夜泰坦 (Wall Street Dark Titan)   : 經典三欄機構量化流 (32%% / 36%% / 32%%) [推薦首選]
echo   [2] 賽博指揮控制台 (Cyber Command Nexus)       : 上下雙層 HUD 作戰總部 (四專家負載條 + 工具匯流排)
echo   [3] 極客工程師雙軌 (Hacker Dual-Engine)       : IDE 代碼視窗居中 (55%% 代碼區 + 靜態 AST 審計)
echo   [4] 四象限防禦堡壘 (Quadratic Citadel)         : 2x2 絕對對稱抗脆弱矩陣 (調研 / 量化 / 代碼 / 交付)
echo   [5] 全景沉浸駕駛艙 (Panoramic Cockpit)        : 全寬大走勢圖發表會大盤 (92%% 極致滿版點陣走勢)
echo.
echo ========================================================================================================
echo.
echo [提示] 請直接按鍵盤數字鍵 [1-5] 拍板選定模板:
choice /C 12345 /N /M ">> 請輸入 [1, 2, 3, 4, 5]: "

if errorlevel 5 (
    set "CHOICE_NUM=5"
    set "TNAME=TEMPLATE_05_Panoramic_Cockpit.md"
    goto SAVE
)
if errorlevel 4 (
    set "CHOICE_NUM=4"
    set "TNAME=TEMPLATE_04_Quadratic_Citadel.md"
    goto SAVE
)
if errorlevel 3 (
    set "CHOICE_NUM=3"
    set "TNAME=TEMPLATE_03_Hacker_Dual_Engine.md"
    goto SAVE
)
if errorlevel 2 (
    set "CHOICE_NUM=2"
    set "TNAME=TEMPLATE_02_Cyber_Command_Nexus.md"
    goto SAVE
)
if errorlevel 1 (
    set "CHOICE_NUM=1"
    set "TNAME=TEMPLATE_01_WallStreet_Dark_Titan.md"
    goto SAVE
)

:SAVE
> "%~dp0selected_ui_template.txt" echo %TNAME%
if exist "G:\我的雲端硬碟\260803_opencode\03_研發專區\PHANTOM_GRID_Aria_Titan" (
    > "G:\我的雲端硬碟\260803_opencode\03_研發專區\PHANTOM_GRID_Aria_Titan\selected_ui_template.txt" echo %TNAME%
)
if exist "C:\Users\user\.gemini\antigravity\worktrees\260803_opencode\start_coding_task" (
    > "C:\Users\user\.gemini\antigravity\worktrees\260803_opencode\start_coding_task\selected_ui_template.txt" echo %TNAME%
)
if exist "C:\260728-code\03_研發專區\PHANTOM_GRID_Aria_Titan" (
    > "C:\260728-code\03_研發專區\PHANTOM_GRID_Aria_Titan\selected_ui_template.txt" echo %TNAME%
)

echo.
echo ========================================================================================================
echo  [統帥拍板成功] 已正式欽點模板 [%CHOICE_NUM%]: %TNAME%
echo.
echo    設定已固化至:
echo    -^> %~dp0selected_ui_template.txt
if exist "G:\我的雲端硬碟\260803_opencode\03_研發專區\PHANTOM_GRID_Aria_Titan" (
    echo    -^> G:\我的雲端硬碟\260803_opencode\03_研發專區\PHANTOM_GRID_Aria_Titan\selected_ui_template.txt
)
echo.
echo    -^> 系統全自動切換至【路線第二站：實車中樞分流調度器總裝 (PG-MOD-14-ORCH)】！
echo ========================================================================================================
echo.
echo 請按任意鍵退出...
pause >nul
