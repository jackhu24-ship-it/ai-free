@echo off
chcp 65001 >nul
title 1 美元兌台幣 (USD/TWD) 即時連續折線走勢圖
echo ========================================================
echo  PHANTOM GRID :: 1 美元兌台幣 (USD/TWD) 即時連續看盤程式
echo  霸丸總指揮官專用特區 (2026 最新立憲版)
echo ========================================================
echo.
echo [1] 正在啟動即時外匯看盤視窗 (每 1 分鐘取樣一次 / 24小時制 / 冒號1秒閃爍)...
python -X utf8 "%~dp0usdtwd_live_chart.py"
pause
