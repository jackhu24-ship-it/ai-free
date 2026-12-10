@echo off
chcp 65001 >nul
title PHANToM Grid :: Master Mind Console
cd /d "%~dp0"
set PYTHONUTF8=1
set PYTHONIOENCODING=utf-8
python -X utf8 "03_研發專區\PHANTOM_GRID_Cognitive_Evolution\06_終端控制台_Level4_CLI\evolution_cli.py"
if %ERRORLEVEL% NEQ 0 pause
