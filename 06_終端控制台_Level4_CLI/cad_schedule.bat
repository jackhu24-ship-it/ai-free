@echo off
chcp 65001 >nul
title PHANToM GRID :: 119-Wire Sovereign Harness Schedule Engine
python "%~dp0cad_schedule_entry.py" %*
pause >nul
