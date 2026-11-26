@echo off
chcp 65001 >nul
title PHANToM Grid :: Agent Vigil Guard (AI Agent 哨兵行為邊界與防迴圈看門狗模組)
color 0B
cd /d "G:\我的雲端硬碟\260803_opencode\04_功能模組庫_Level2_Modules\完成共接\agent_vigil_guard"
set PYTHONUTF8=1
set PYTHONIOENCODING=utf-8
python -X utf8 cli.py %*
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo ===============================================================================
    echo [ERROR] 控制台執行異常，已暫停窗口防閃退。
    echo ===============================================================================
    pause
)
