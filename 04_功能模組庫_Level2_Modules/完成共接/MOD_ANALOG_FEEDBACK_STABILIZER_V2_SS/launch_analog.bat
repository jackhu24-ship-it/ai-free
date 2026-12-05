@echo off
setlocal
set HERE=%~dp0
set PYTHONIOENCODING=utf-8
cd /d "%HERE%"
if "%~1"=="" (
  python "03_cli\analog_stabilizer_cli.py" --spec "config\sample_spec.json"
) else if "%~1"=="test" (
  python "04_tests_and_verification\run_test_task.py"
) else if "%~1"=="json" (
  python "03_cli\analog_stabilizer_cli.py" --spec "config\sample_spec.json" --json
) else (
  python "03_cli\analog_stabilizer_cli.py" --spec "%~1"
)
echo.
pause
