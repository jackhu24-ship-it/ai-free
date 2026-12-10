@echo off
setlocal
chcp 65001 >nul
title 02_開機自動掛載8GB_RAM_Disk_R槽
cd /d "%~dp0\.."
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0\..\scripts\setup_imdisk_ramdisk.ps1"
pause
