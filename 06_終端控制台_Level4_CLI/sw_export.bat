@echo off
setlocal
set PYTHONUTF8=1
python "%~dp0sw_export_entry.py" %*
endlocal
