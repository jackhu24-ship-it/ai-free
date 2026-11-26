@echo off
setlocal
chcp 65001 >nul
title PHANToM Grid :: PG-MOD-52-TOOL-GENESIS Level 6 Master CLI
python "%~dp0..\04_功能模組庫_Level2_Modules\autonomous_tool_genesis\cli.py" %*
if errorlevel 1 pause
