@echo off
title PHANTOM GRID :: ARIA-TITAN MASTER CONTROLLER
color 0A

echo ========================================================
echo   PHANTOM GRID :: ARIA-TITAN MASTER CONTROLLER
echo ========================================================
echo.

set CARGO_TARGET_DIR=C:\cargo_target
set PROJECT_DIR=G:\我的雲端硬碟\260803_opencode\03_研發專區\PHANTOM_GRID_Aria_Titan\crates\phantom_core

if not exist "%PROJECT_DIR%" (
    echo [ERROR] 找不到專案路徑: %PROJECT_DIR%
    pause
    exit /b 1
)

cd /d "%PROJECT_DIR%"

if not exist "C:\cargo_target\release\phantom_core.dll" (
    echo [INFO] 編譯 Rust 微內核...
    cargo build --release
)

if not exist "phantom_master_brain.py" (
    echo [ERROR] 找不到主控程式 phantom_master_brain.py
    pause
    exit /b 1
)

echo [OK] 啟動神兵總控中心...
python phantom_master_brain.py

echo.
echo ========================================================
pause