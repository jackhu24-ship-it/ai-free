@echo off
setlocal
chcp 65001 >nul
title PHANToM Grid :: PG-MOD-25-RUST-LLM-V2 Sovereign Master CLI
python "%~dp0..\04_功能模組庫_Level2_Modules\rust_zero_copy_llm\cli.py" %*
if errorlevel 1 pause
