@echo off
setlocal
set PYTHONUTF8=1
python "%~dp0cad_suite_entry.py" %*
endlocal
