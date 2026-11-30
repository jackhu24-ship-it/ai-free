@echo off
set PYTHONUTF8=1
chcp 65001 >nul
python -X utf8 "%~dp0scripts\run_selftest_matrix.py" %*
if errorlevel 2 pause
