@echo off
setlocal
cd /d "%~dp0"
if exist cli.py (python cli.py %*) else (echo [+] Module Ready: MOD_SOLIDWORKS_EXPORT_ENGINE)
endlocal
