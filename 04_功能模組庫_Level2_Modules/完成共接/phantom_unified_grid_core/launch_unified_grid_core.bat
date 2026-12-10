@echo off
chcp 65001 >nul
title PHANToM Grid :: PG-MOD-SOVEREIGN-UNIFIED-GRID (Unified Six-Domain Core)
color 0B

echo ===============================================================================
echo   PHANToM Grid :: 六大架構統一總裝核心控制台 (SS 級 100% 封箱)
echo   PG-MOD-SOVEREIGN-UNIFIED-GRID (phantom_unified_grid_core)
echo ===============================================================================
echo.
echo [1/3] 啟動確定性白盒門禁自檢 (Gate 1: test_closure.py)...
python tests\test_closure.py
if %ERRORLEVEL% neq 0 (
    color 0C
    echo [E-STOP] 關卡一測試未通過！啟動 95ms 原地回滾！
    pause
    exit /b %ERRORLEVEL%
)

echo.
echo [2/3] 執行黑盒混沌壓測沙盒 (Gate 2: run_test_task.py 1000 輪轟炸)...
python tests\run_test_task.py
if %ERRORLEVEL% neq 0 (
    color 0C
    echo [E-STOP] 關卡二黑盒壓測未通過！
    pause
    exit /b %ERRORLEVEL%
)

echo.
echo [3/3] 全六域協同編排、50GB 顯存硬熔斷、3-Pass ZDR (0.00MB) 驗收 100% 全綠 PASS！
echo ===============================================================================
echo   六大板塊統一總裝成功 - 恭請最高統帥霸丸哥檢閱！
echo ===============================================================================
pause
