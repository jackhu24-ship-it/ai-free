@echo off
chcp 65001 >nul
title PHANToM Grid :: The Sovereign Master CLI (神兵總督控制台 v2.0)
color 0A
cd /d "%~dp0"
set PYTHONUTF8=1
set PYTHONIOENCODING=utf-8
python -X utf8 "00_👑_霸丸總指揮官專用特區\phantom_cli.py" %*
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo ===============================================================================
    echo [ERROR] 控制台執行異常，已暫停窗口防閃退。
    echo ===============================================================================
    pause
)
