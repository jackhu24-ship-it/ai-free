@echo off
chcp 65001 >nul
echo =======================================================================
echo   PHANToM Grid :: USB-CAN 500K Real-time Bus Monitor ^& Packet Sniffer
echo =======================================================================
set DURATION=%1
if "%DURATION%"=="" set DURATION=10
echo [INFO] Baud Rate: 500 Kbps, Duration: %DURATION% seconds...
python "%~dp0can_sniffer_500k.py" %DURATION%
pause
