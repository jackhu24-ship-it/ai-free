@echo off
chcp 65001 >nul
title PHANToM GRID :: 一鍵全自動安裝與雙端點火啟動總控 (v9.0.0 旗艦版)
color 0A
cd /d "%~dp0"

echo ========================================================================================================
echo  👑 PHANToM GRID :: 一鍵全自動安裝與雙端點火啟動中樞 (v9.0.0-100PCT-SOVEREIGN)
echo     最高統帥：Jack Hu (霸丸哥)  |  正任指揮官兼秘書長：小米
echo ========================================================================================================
echo.

where python >nul 2>&1
if errorlevel 1 (
    echo ❌ [錯誤] 系統未檢測到 Python 環境！
    echo 請先安裝 Python 3.10 或以上版本，並務必勾選「Add python.exe to PATH」！
    echo 官方下載網址：https://www.python.org/downloads/
    echo.
    pause
    exit /b 1
)

python scripts\setup_and_ignite.py --profile full --install-missing %*
if errorlevel 1 (
    echo.
    echo ❌ [警告] 安裝或點火過程遇到異常，請檢查上述輸出記錄！
    echo.
    pause
    exit /b 1
)

echo.
echo ========================================================================================================
echo  🎉 全軍服務已在背景常駐守護中！瀏覽器已自動開啟戰情控制台！
echo     [Port 9091 戰情 HUD]: http://127.0.0.1:9091/hud
echo     [Port 9091 視聽室]:   http://127.0.0.1:9091/vision
echo     [Port 9090 遙測板]:   http://127.0.0.1:9090/dashboard
echo  請按任意鍵退出此安裝引導視窗...
echo ========================================================================================================
pause >nul
