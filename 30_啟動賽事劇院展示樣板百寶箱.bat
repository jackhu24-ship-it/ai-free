@echo off
chcp 65001 >nul
echo =========================================================================
echo   PHANToM GRID :: MOD-102-SHOWCASE-CINEMA 劇院級展示樣板百寶箱
echo =========================================================================
echo.
echo [1] 啟動 PG-SHOWCASE-01 (Kai Studio 4幕式鏈上託管微交互樣板 - 第一名)
echo [2] 啟動 PG-SHOWCASE-02 (Forgepath 德州工業供應鏈證據鏈樣板 - 第二名)
echo [3] 啟動 PG-SHOWCASE-03 (Sigilint GIS 地理遙測 ✕ 真人PIP樣板 - 第三名)
echo [4] 開啟展示樣板大總表 (SHOWCASE_TEMPLATES_REGISTRY.md)
echo [5] 退出
echo.
set /p opt="請選擇啟動項目 (1-5): "

if "%opt%"=="1" (
    echo 正在啟動 PG-SHOWCASE-01...
    start "" "03_研發專區\PHANTOM_GRID_Showcase_Cinema\01_PG_SHOWCASE_01_Escrow_Milestone\PG_SHOWCASE_01_ESCROW.html"
    exit /b
)
if "%opt%"=="2" (
    echo 正在啟動 PG-SHOWCASE-02...
    start "" "03_研發專區\PHANTOM_GRID_Showcase_Cinema\02_PG_SHOWCASE_02_Forgepath_Supplier_Desk\PG_SHOWCASE_02_FORGEPATH.html"
    exit /b
)
if "%opt%"=="3" (
    echo 正在啟動 PG-SHOWCASE-03...
    start "" "03_研發專區\PHANTOM_GRID_Showcase_Cinema\03_PG_SHOWCASE_03_Sigilint_Well_Monitor\PG_SHOWCASE_03_SIGILINT.html"
    exit /b
)
if "%opt%"=="4" (
    start "" "03_研發專區\PHANTOM_GRID_Showcase_Cinema\SHOWCASE_TEMPLATES_REGISTRY.md"
    exit /b
)
exit /b
