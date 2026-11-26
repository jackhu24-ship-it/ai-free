@echo off
chcp 65001 >nul
title PHANToM GRID :: PG-MOD-47-AUTO-SUBMISSION-MATRIX
echo ==============================================================================
echo [PHANToM GRID] Launching PG-MOD-47-AUTO-SUBMISSION-MATRIX 4-Phase State Machine
echo Standards: Rule 65 / Rule 203 (0%% Prize) / Rule 204 (PDF) / Rule 206 (Customs)
echo ==============================================================================
python "%~dp0src\runner.py"
echo.
echo [PHANToM GRID] Executing White-Box 5-Gate Closure Tests...
pytest "%~dp0tests\test_closure.py" -v
echo.
echo [PHANToM GRID] Executing Black-Box Continuous Chaos Ingress...
python "%~dp0tests\run_test_task.py"
echo.
echo ==============================================================================
echo [PHANToM GRID] Execution Finished. Review WORM Receipts in assets/audit_receipts/
echo ==============================================================================
pause
