@echo off
chcp 65001 >nul
title PHANToM GRID :: 開機自檢守護哨兵 (BOOT SENTINEL)
color 0B
cd /d "%~dp0"
echo ================================================================================
echo 👑 PHANToM GRID :: 開機自檢守護哨兵 (BOOT SENTINEL 2.0)
echo 🎖️ 最高統帥: Jack Hu (霸丸哥) ✕ ASIL-D 零腦裂中樞
echo ================================================================================
echo.
if exist "%~dp0boot_sentinel_guard.ps1" (
    powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0boot_sentinel_guard.ps1"
) else if exist "%~dp0..\05_測試報告與健檢記錄\boot_sentinel_guard.ps1" (
    powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0..\05_測試報告與健檢記錄\boot_sentinel_guard.ps1"
) else if exist "%~dp0..\..\03_研發專區\PHANTOM_GRID_Aria_Titan\boot_sentinel_guard.ps1" (
    powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0..\..\03_研發專區\PHANTOM_GRID_Aria_Titan\boot_sentinel_guard.ps1"
) else (
    echo [ERROR] 找不到 boot_sentinel_guard.ps1 守護哨兵腳本！
)
echo.
echo ================================================================================
echo 哨兵自檢完畢！按任意鍵返回練功房...
echo ================================================================================
pause >nul
