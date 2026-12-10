@echo off
chcp 65001 >nul
title PHANToM Grid :: 71 Sovereign Modules & 12-Track Nexus Bus Console (v10.5.0)
python "G:\我的雲端硬碟\260803_opencode\sovereign_master_console.py" %*
if "%1"=="" pause
