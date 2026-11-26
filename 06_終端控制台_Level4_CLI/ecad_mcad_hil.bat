@echo off
setlocal
chcp 65001 >nul
title PHANToM Grid :: PG-MOD-41-ECAD-MCAD-HIL Sovereign Master CLI
python "%~dp0..\04_功能模組庫_Level2_Modules\ecad_mcad_hil_engine\cli.py" %*
if errorlevel 1 pause
