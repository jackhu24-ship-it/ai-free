@echo off
chcp 65001 >nul
title PHANToM GRID :: 收工防禦查哨 (SHUTDOWN WATCHDOG)
color 0A
cd /d "%~dp0"
echo ================================================================================
echo ?? PHANToM GRID :: 收工防禦查哨 (SHUTDOWN SENTINEL)
echo ??? 最高統帥: Jack Hu 哥
echo ??? 守護目標: 杜絕偷渡客、確保母庫 SSOT 純淨、全域零熵增收工
echo ================================================================================
echo.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0boot_sentinel_guard.ps1" -Shutdown
echo.
echo ================================================================================
echo 查哨巡邏完畢！按任意鍵即可安心關閉視窗收工...
echo ================================================================================
pause >nul