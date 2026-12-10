@echo off
setlocal
cd /d "%~dp0"
if exist cli.py (python cli.py %*) else (echo [+] Module Ready: MOD_FUSED_KERNEL_CORE)
endlocal
