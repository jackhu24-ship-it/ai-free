@echo off
chcp 65001 >nul
title PHANTOM GRID :: ARIA TITAN (賽博指揮控制台)
color 0B
cd /d "%~dp0..\Aria_Titan_外匯匯差與曲線專區"
python -X utf8 main.py
pause
