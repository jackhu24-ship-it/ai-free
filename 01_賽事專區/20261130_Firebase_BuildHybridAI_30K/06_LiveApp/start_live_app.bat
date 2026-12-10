@echo off
title PHANToM GRID - Firebase HybridEdge Live Server
echo =================================================================
echo   PHANToM GRID :: Firebase HybridEdge Live Server (Port 8080)
echo   Google Firebase #BuildHybridAI 2026 Hackathon Official Live App
echo =================================================================
echo.
echo Starting Python HTTP Server at http://localhost:8080 ...
echo Press Ctrl+C in this window to stop the server anytime.
echo.
python "%~dp0app.py"
pause
