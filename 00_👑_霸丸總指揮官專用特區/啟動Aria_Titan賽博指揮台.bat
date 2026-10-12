@echo off
chcp 65001 >nul
title PHANTOM GRID :: ARIA TITAN (霸丸總指揮官專用控制台)
color 0B

cd /d "G:\我的雲端硬碟\260803_opencode\03_研發專區\PHANTOM_GRID_Aria_Titan"

python -X utf8 main.py

if errorlevel 1 (
    echo.
    echo [切換 C 槽極速戰鬥鏡像啟動]
    cd /d "C:\260728-code\03_研發專區\PHANTOM_GRID_Aria_Titan"
    python -X utf8 main.py
)

pause
