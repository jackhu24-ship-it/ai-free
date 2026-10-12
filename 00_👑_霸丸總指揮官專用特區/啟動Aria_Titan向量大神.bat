@echo off
chcp 65001 >nul
title PHANTOM GRID :: ARIA TITAN (賽博指揮控制台)
color 0B

cd /d "%~dp0..\03_研發專區\PHANTOM_GRID_Aria_Titan"

python -X utf8 main.py

if errorlevel 1 (
    echo.
    echo [RUNNING FROM C-DRIVE MIRROR]
    cd /d "C:\260728-code\03_研發專區\PHANTOM_GRID_Aria_Titan"
    python -X utf8 main.py
)

pause
