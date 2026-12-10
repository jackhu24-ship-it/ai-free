@echo off
setlocal
chcp 65001 >nul
title PHANToM Grid :: PG-MOD-53-BYZANTINE-LATTICE-MESH Level 6 Master CLI
python "%~dp0..\04_功能模組庫_Level2_Modules\byzantine_lattice_mesh\cli.py" %*
if errorlevel 1 pause
