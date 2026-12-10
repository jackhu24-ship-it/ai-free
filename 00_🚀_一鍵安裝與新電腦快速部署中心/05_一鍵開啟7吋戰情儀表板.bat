@echo off
setlocal
chcp 65001 >nul
title 05_一鍵開啟7吋戰情儀表板
cd /d "%~dp0\.."
call launch_dynamic_dashboard.bat
pause
