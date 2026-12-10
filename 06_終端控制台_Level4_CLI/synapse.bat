@echo off
chcp 65001 >nul
cd /d "%~dp0.."
python 04_功能模組庫_Level2_Modules/embodied_synapse_engine/cli.py %*
