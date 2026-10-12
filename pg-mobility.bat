@echo off
rem PHANTOM GRID :: TITANIUM MOBILITY AND MAAS DISPATCH BRAIN CLI Launcher
rem Commanded by Jack Hu
setlocal
python -X utf8 "%~dp0tools\phantom_grid_mobility\phantom_grid_mobility.py" %*
endlocal
