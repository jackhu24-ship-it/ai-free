@echo off
setlocal
set PYTHONUTF8=1
python "%~dp0sw_batch_entry.py" %*
endlocal
