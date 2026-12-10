@echo off
chcp 65001 >nul
python "%~dp0..\..\sovereign_master_console.py" --choice 99
pause
