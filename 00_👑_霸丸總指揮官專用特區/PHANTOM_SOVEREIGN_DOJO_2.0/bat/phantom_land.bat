@echo off
cd /d "%~dp0.."
echo ======================================
echo  PHANTOM FCC 圖形工作台啟動器 [19]
echo  DOJO 2.0 ^| 先跑落地預覽 ^| 再開 VS Code
echo ======================================
echo.
echo [1/2] 執行落地預覽 --dry-run ...
python tools\sync_phantom_land.py --dry-run
echo.
echo [2/2] 啟動 VS Code 圖形工作台 ...
where code >nul 2>&1 && (code phantom_visual.code-workspace) || if exist "%LOCALAPPDATA%\Programs\Microsoft VS Code\bin\code.cmd" ("%LOCALAPPDATA%\Programs\Microsoft VS Code\bin\code.cmd" phantom_visual.code-workspace) else (echo [錯誤] 找不到 VS Code CLI，請先安裝 VS Code 並將 code 加入 PATH)
pause
