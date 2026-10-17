@echo off
chcp 65001 >nul
title PHANToM GRID :: 一鍵安裝與全域 Agent 狀態對焦檢測
color 0B
cd /d "%~dp0"

echo ================================================================================
echo  👑 PHANToM GRID :: 一鍵安裝 AGENTS 與全域戰備對焦巡檢 (防脫勾強化版 M278)
echo ================================================================================
echo.

python install_agents.py
if errorlevel 1 (
    echo.
    echo ❌ [安裝檢測異常退出]
    pause
    exit /b 1
)

echo.
pause
