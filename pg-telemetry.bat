@echo off
set PYTHONUTF8=1
python -X utf8 "%~dp0tools\phantom_grid_telemetry\phantom_grid_telemetry.py" %*
