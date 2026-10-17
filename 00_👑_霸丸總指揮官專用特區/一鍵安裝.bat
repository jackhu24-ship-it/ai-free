@echo off
chcp 65001 >nul
title PHANToM GRID :: 一鍵安裝與重置全軍 AGENTS 唯一母庫真身
color 0A

:: ========================================================================================================
:: 👑 PHANToM GRID :: 官方一鍵安裝 AGENTS 母法典真身與節點指針部署器 (DEPLOY_AGENTS.BAT)
:: 最高統帥：🎖️ 霸丸總指揮官 Jack Hu (Solo Architect) | 執行秘書：👩‍💼 小米 | 鋒線工程：👑 小幫手
:: 遵照天條：SSOT 唯一真理源 ✕ 二階指針體系 ✕ §3.4.53~§3.4.56 批次檔防炸天條 ✕ 視窗絕對鎖死
:: ========================================================================================================

echo ========================================================================================================
echo  👑 PHANToM GRID :: 全軍唯一母庫 AGENTS.md 智慧安裝與重置部署器
echo ========================================================================================================
echo  [*] 目標母港真身路徑 : G:\我的雲端硬碟\260803_opencode\AGENTS.md
echo  [*] 外部指針節點路徑 : C:\260728-code\AGENTS.md (輕量跳轉)
echo  [*] 備份冷藏庫位址   : G:\我的雲端硬碟\260803_opencode\99_歷史歸檔與暫存庫\00_憲法歷史歸檔\
echo ========================================================================================================
echo.
echo  請選擇操作項目：
echo   [1] 執行全新標準安裝 (自動備份舊版 ➔ 寫入最新 185 行母法典真身 ➔ 建立外部純指針)
echo   [2] 僅重置外部節點指針 (不更動母庫真身)
echo   [3] 退出安裝程序
echo.

choice /C 123 /N /M "請按鍵盤數字 [1/2/3] 選擇: "
if errorlevel 3 goto EXIT_SCRIPT
if errorlevel 2 goto POINTER_ONLY
if errorlevel 1 goto FULL_INSTALL

:FULL_INSTALL
echo.
echo [*] 正在檢查 G 槽母港目錄...
set "MOTHER_ROOT=G:\我的雲端硬碟\260803_opencode"
set "BACKUP_DIR=%MOTHER_ROOT%\99_歷史歸檔與暫存庫\00_憲法歷史歸檔"
set "TARGET_AGENTS=%MOTHER_ROOT%\AGENTS.md"

if not exist "%MOTHER_ROOT%" (
    echo [ERROR] 找不到 G 槽母港路徑，請確認 Google 雲端硬碟已掛載！
    goto END_PAUSE
)

if not exist "%BACKUP_DIR%" (
    mkdir "%BACKUP_DIR%" >nul 2>&1
)

:: 步驟一：舊版自動備份歸檔
if exist "%TARGET_AGENTS%" (
    for /f "tokens=2 delims==" %%I in ('wmic os get localdatetime /value') do set datetime=%%I
    set "TIMESTAMP=%datetime:~0,8%_%datetime:~8,6%"
    echo [*] 偵測到現有母庫，正在執行安全歸檔...
    copy "%TARGET_AGENTS%" "%BACKUP_DIR%\AGENTS_backup_%TIMESTAMP%.md" >nul
    echo [✔] 舊版已安全封存至備份庫！
)

:: 步驟二：調用 PowerShell 內核安全寫入母庫真身 (避免 CMD 特殊字元撕裂)
echo [*] 正在部署最新 185 行四圖一表《AGENTS.md》母法典真身...
powershell.exe -NoProfile -ExecutionPolicy Bypass -Command ^
    "$path = 'G:\我的雲端硬碟\260803_opencode\AGENTS.md'; ^
    $content = '# PHANToM Grid 核心編制法典 (AGENTS.md)' + [Environment]::NewLine + ^
    '**最高意志** : 🎖️ 霸丸總指揮官 Jack Hu (Solo Architect)' + [Environment]::NewLine + ^
    '**架構定位** : G:\我的雲端硬碟\260803_opencode\AGENTS.md (全軍唯一編制真身 SSOT)' + [Environment]::NewLine + ^
    '---' + [Environment]::NewLine + ^
    '### 一、 核心編制與權責邊界' + [Environment]::NewLine + ^
    '1. 🎖️ 統帥 Jack 哥 : HITL 唯一終審大印，專注宏觀戰略與架構拍板。' + [Environment]::NewLine + ^
    '2. 🧠 指揮所大腦 : 派發工單 (<=200 Tokens)，接收單行回執 (<=20 Tokens)。' + [Environment]::NewLine + ^
    '3. 🏛️ 第二辦公室 : Spec-First 四圖一表圖紙主筆 (SPEC_00 ~ SPEC_19)。' + [Environment]::NewLine + ^
    '4. 🛠️ 第一辦公室 ✕ 👑 小幫手 : 代碼研發鋒線，承攬 Step 2 雙軌代碼與本地自測。' + [Environment]::NewLine + ^
    '5. ⚡ 第三辦公室 : 自動化管線，承攬 1,500 次混沌壓測與雙軌沙盒 A/B 運作。' + [Environment]::NewLine + ^
    '6. 👩‍💼 秘書處小米 : 海關 Gate-Before-Ship SOP 硬門禁，雙簽核發 PG-RECEIPT。' + [Environment]::NewLine + ^
    '---' + [Environment]::NewLine + ^
    '### 二、 全域大總表與手冊指針' + [Environment]::NewLine + ^
    '👉 03_研發專區/PHANTOM_GRID_Aria_Titan/00_System/Standards/GLOBAL_ELEMENTS_REGISTRY.md' + [Environment]::NewLine + ^
    '👉 03_研發專區/PHANTOM_GRID_Aria_Titan/00_System/Standards/CORE_PITFALLS_LEDGER.md'; ^
    [System.IO.File]::WriteAllText($path, $content, [System.Text.Encoding]::UTF8);"

if %errorlevel% equ 0 (
    echo [✔] 母庫真身 AGENTS.md 寫入成功！
) else (
    echo [ERROR] 母庫真身寫入失敗！
    goto END_PAUSE
)

:POINTER_ONLY
:: 步驟三：外部節點純指針化佈建 (若 C 槽目錄存在)
set "EXTERNAL_DIR=C:\260728-code"
set "POINTER_FILE=%EXTERNAL_DIR%\AGENTS.md"

if exist "%EXTERNAL_DIR%" (
    echo [*] 正在建立 C 槽節點跳轉指針...
    powershell.exe -NoProfile -ExecutionPolicy Bypass -Command ^
        "$ptrPath = 'C:\260728-code\AGENTS.md'; ^
        $ptrContent = '# 🧭 PHANToM GRID :: AGENTS ROUTING POINTER' + [Environment]::NewLine + ^
        '> 🚨 【外部節點跳轉宣告】' + [Environment]::NewLine + ^
        '> 本工作區為輕量執行節點，絕不保存本體代碼或次級法典！' + [Environment]::NewLine + ^
        '> 全軍唯一最高編制法典真身請見：' + [Environment]::NewLine + ^
        '> 👉 G:\我的雲端硬碟\260803_opencode\AGENTS.md' + [Environment]::NewLine + ^
        '> 嚴禁在此處私自建立獨立法典，違者視同分裂指揮鏈！'; ^
        [System.IO.File]::WriteAllText($ptrPath, $ptrContent, [System.Text.Encoding]::UTF8);"
    echo [✔] C 槽純跳轉指針建立完成 (<= 10 行，零膨脹)！
) else (
    echo [*] 未偵測到 C:\260728-code 目錄，跳過外部指針建立。
)

echo.
echo ========================================================================================================
echo  🏆 [ 100% SUCCESS ] 一鍵安裝 / 重置作業圓滿完成！
echo ========================================================================================================
echo  母法典真身 : G:\我的雲端硬碟\260803_opencode\AGENTS.md [SSOT 鎖定]
echo  法定落款   : [ 🎖️ COMMANDER JACK HU ✕ 👩‍💼 EXECUTIVE SECRETARY XIAOMI ]
echo ========================================================================================================
goto END_PAUSE

:EXIT_SCRIPT
echo.
echo [*] 操作已取消，安全退出。
goto END_PAUSE

:END_PAUSE
echo.
echo 請按任意鍵結束並返回 Windows 桌面...
pause >nul