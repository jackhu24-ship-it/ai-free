@echo off
chcp 65001 >nul
title PHANToM GRID :: 開機自檢守護哨兵 (BOOT SENTINEL)
color 0B
cd /d "%~dp0"
echo ================================================================================
echo ??? PHANToM GRID :: 開機自檢守護哨兵 (BOOT SENTINEL)
echo ??? 最高統帥: Jack Hu 哥
echo ?? 唯一真理源: G:\我的雲端硬碟\260803_opencode\AGENTS.md
echo ================================================================================
echo.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0boot_sentinel_guard.ps1"
echo.
echo ================================================================================
echo 哨兵自檢完畢！按任意鍵返回控制台...
echo ================================================================================
pause >nul