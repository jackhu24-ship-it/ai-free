@echo off
setlocal
cd /d "%~dp0"
if exist cli.py (python cli.py %*) else (echo [+] Module Ready: mod_75_provost_marshal)
endlocal
