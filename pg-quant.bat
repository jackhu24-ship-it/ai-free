@echo off
rem PHANTOM GRID :: TITANIUM QUANTUM SENTINEL CLI Launcher
rem Commanded by Jack Hu
setlocal
python -X utf8 "%~dp0tools\phantom_grid_quant\phantom_grid_quant.py" %*
endlocal
