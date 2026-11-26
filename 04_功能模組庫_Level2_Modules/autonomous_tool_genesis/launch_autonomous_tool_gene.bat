@echo off
setlocal
cd /d "%~dp0"
if exist cli.py (python cli.py %*) else (echo [+] Module Ready: autonomous_tool_genesis)
endlocal
