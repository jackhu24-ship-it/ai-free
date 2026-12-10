@echo off
setlocal
chcp 65001 >nul
title 04_一鍵過河卒子同步母庫
cd /d "%~dp0\.."
call 過河.bat
pause
