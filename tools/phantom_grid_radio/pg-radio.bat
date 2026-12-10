@echo off
setlocal
set PYTHONUTF8=1
python -X utf8 "%~dp0phantom_grid_radio.py" %*
endlocal
