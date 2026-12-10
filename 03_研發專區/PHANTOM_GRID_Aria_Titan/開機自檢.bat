@echo off
title PHANToM GRID :: BOOT SENTINEL
color 0B
cd /d "%~dp0"
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0boot_sentinel_guard.ps1"
pause