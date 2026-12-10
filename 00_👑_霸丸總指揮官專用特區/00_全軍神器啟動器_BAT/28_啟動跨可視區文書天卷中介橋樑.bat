@echo off
setlocal
chcp 65001 >nul
title PHANToM Grid :: MOD_TYPOGRAPHY_BRIDGE CLI
cd /d "%~dp0..\.."
python -u "04_功能模組庫_Level2_Modules\mod_typography_bridge\03_cli\cli.py" %*
if errorlevel 1 pause
