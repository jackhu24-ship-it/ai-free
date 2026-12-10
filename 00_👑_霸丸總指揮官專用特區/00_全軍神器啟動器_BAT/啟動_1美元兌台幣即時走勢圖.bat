@echo off
chcp 65001 >nul
title 1 美元兌台幣 (USD/TWD) 即時連續折線走勢圖
echo ========================================================
echo  PHANTOM GRID :: 1 美元兌台幣 (USD/TWD) 即時連續看盤程式
echo  霸丸總指揮官專用特區 (2026 最新立憲版)
echo ========================================================
cd /d "%~dp0..\Aria_Titan_外匯匯差與曲線專區"
python -X utf8 usdtwd_live_chart.py
pause
