@echo off
chcp 65001 >nul
setlocal
echo =======================================================
echo PHANToM Grid RAM Disk (R:\) Setup Launcher
echo =======================================================
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\setup_imdisk_ramdisk.ps1"
pause
