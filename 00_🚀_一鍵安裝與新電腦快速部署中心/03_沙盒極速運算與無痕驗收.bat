@echo off
setlocal
chcp 65001 >nul
title 03_沙盒極速運算與無痕驗收
cd /d "%~dp0\.."
echo =======================================================
echo 🚀 PHANToM Grid :: 沙盒極速運算與無痕驗收 (Rule 215)
echo =======================================================
set /p MOD_NAME="請輸入模組名稱 (直接按 Enter 預設跑 M116 實體雲台): "
if "%MOD_NAME%"=="" set MOD_NAME=M116_Autonomous_Visual_Servo_Gimbal_HIL
call sandbox_run.bat "%MOD_NAME%" "python tests/test_closure_ss.py"
pause
