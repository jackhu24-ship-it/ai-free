@echo off
chcp 65001 >nul
title PHANToM GRID :: PG-MOD-46-VEHICLE-CAN-EMC-HIL
echo ==============================================================================
echo [PHANToM GRID] Launching PG-MOD-46-VEHICLE-CAN-EMC-HIL 4-Phase State Machine
echo Standards: ISO 26262 ASIL-D / ISO 11898-2 CAN-FD / ISO 7637-2 / ISO 11452-4
echo ==============================================================================
python "%~dp0src\runner.py"
echo.
echo [PHANToM GRID] Executing White-Box 5-Gate Closure Tests...
pytest "%~dp0tests\test_closure.py" -v
echo.
echo [PHANToM GRID] Executing Black-Box Continuous Chaos Stress Ingress...
python "%~dp0tests\run_test_task.py"
echo.
echo ==============================================================================
echo [PHANToM GRID] Execution Finished. Review WORM Receipts in assets/audit_receipts/
echo ==============================================================================
pause
