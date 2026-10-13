@echo off
title PHANToM GRID :: SHUTDOWN WATCHDOG
color 0A
cd /d "%~dp0"
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0boot_sentinel_guard.ps1" -Shutdown
pause