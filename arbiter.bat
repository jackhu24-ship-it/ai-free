@echo off
chcp 65001 >nul
title PHANToM GRID - Local Brain Arbiter CLI
cd /d "%~dp0"
python src/engine/local_brain_arbiter.py %*
if errorlevel 1 (
    echo [ERROR] Arbiter execution failed!
    pause
)
