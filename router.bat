@echo off
chcp 65001 >nul
python "%~dp0src\agent_router_gateway.py" %*
