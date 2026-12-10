@echo off
chcp 65001 >nul
title 👑 ARIA TITAN 四合一全景旗艦外匯戰情儀 V2.0
cd /d "%~dp0..\Aria_Titan_外匯匯差與曲線專區"
if exist "titan_quad_fleet_chart_v2.py" (
    python -X utf8 titan_quad_fleet_chart_v2.py
) else (
    python -X utf8 titan_quad_fleet_chart.py
)
pause
