@echo off
chcp 65001 >nul
echo ============================================================================
echo 🚀 [PHANToM Grid] 一鍵點火：拉起 7 吋 HUD 腳本接收台 (:9091/hud)
echo ============================================================================
start "" http://127.0.0.1:9091/hud
python "%USERPROFILE%\phantom_ssot_local\hud_script_receiver.py"
pause
