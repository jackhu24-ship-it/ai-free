@echo off
chcp 65001 >nul
title PHANToM GRID :: ARIA-TITAN CYBER COMMAND NEXUS
color 0A

:: 切換至批次檔所在目錄
cd /d "%~dp0"

echo ================================================================================
echo ⚡ PHANToM GRID :: ARIA-TITAN 賽博戰情儀表板
echo ⚡ 統帥: 霸丸總指揮官 Jack Hu
echo ⚡ 核心狀態: Native Rust Microkernel (100k+ TPS / AVX2 FMA)
echo ================================================================================
echo.

:: 優先檢查 benches 目錄下的腳本
if exist "benches\demo_cyber_dashboard.py" (
    cd benches
    python -X utf8 demo_cyber_dashboard.py
    goto END
)

:: 次選直接執行同目錄腳本
if exist "demo_cyber_dashboard.py" (
    python -X utf8 demo_cyber_dashboard.py
    goto END
)

echo [ERROR] 找不到 demo_cyber_dashboard.py，請確認檔案位置！
pause
exit /b 1

:END
echo.
echo ================================================================================
echo 戰情室展示執行完畢，按任意鍵返回控制台...
echo ================================================================================
pause >nul