@echo off
chcp 65001 >nul
echo ===============================================================================
echo 🚀 [PHANToM Grid] 收工＝過河：本機 SSOT 固化與 G:\ 雲端母庫單向原子備份
echo ===============================================================================
python "%~dp0scripts\ssot_local_manager.py" record "SOVEREIGN_CROSSING" "收工＝過河天條執行：本機SSOT單向原子鏡像備份至G槽母庫"
python "%~dp0scripts\ssot_local_manager.py" backup
if %ERRORLEVEL% leq 7 (
    echo.
    echo [✓] 本班作戰圓滿結束！戰果已安全過河入庫 G:\我的雲端硬碟\260803_opencode！
) else (
    echo.
    echo [X] 收工過河備份異常，退出碼：%ERRORLEVEL%
)
pause
