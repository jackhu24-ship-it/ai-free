@echo off
chcp 65001 >nul
echo ========================================================
echo  PHANToM Grid :: 大腦消腫 ✕ 全域常用 30 ✕ 專案全套 209 技能調度器
echo ========================================================
echo [1/2] 確保專案全套神兵 (209 尊) 與雲端母庫完整同步...
if exist "G:\我的雲端硬碟\260803_opencode" (
    robocopy ".agents\skills" "G:\我的雲端硬碟\260803_opencode\.agents\skills" /E /NFL /NDL /NJH /NJS >nul
    echo  -> 雲端專案神兵庫 (209 尊) 同步完成！
) else (
    echo  -> [提示] 未偵測到 G 槽，本地專案庫保持完好。
)
echo [2/2] 刷新全域 30 尊常用核心神兵...
powershell -ExecutionPolicy Bypass -File "scratch\slim_global_skills.ps1" >nul
echo ========================================================
echo  [PASS] 大腦極速消腫完成！全域 30 核心在線，專案 209 全套備用！
echo ========================================================
