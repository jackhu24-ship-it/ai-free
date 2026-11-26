@echo off
chcp 65001 >nul
title PHANToM Grid :: Sovereign Master Command Console (v10.5.0)
python "G:\我的雲端硬碟\260803_opencode\sovereign_master_console.py" %*
if "%1"=="" pause
