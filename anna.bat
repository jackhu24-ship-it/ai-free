@echo off
chcp 65001 >nul
cd /d "%~dp0"
python "01_賽事專區\202611_DoraHacks_Anna_AI_App_Builder\06_LiveApp\app.py" %*
