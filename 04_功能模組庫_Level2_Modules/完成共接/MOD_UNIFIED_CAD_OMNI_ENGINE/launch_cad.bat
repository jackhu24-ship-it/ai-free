@echo off
setlocal
set HERE=%~dp0
set PYTHONIOENCODING=utf-8
cd /d "%HERE%"
if "%~1"=="" (
  python "03_cli\omni_cad_cli.py"
) else if "%~1"=="test" (
  python "04_tests_and_verification\run_test_task.py"
) else if "%~1"=="probe" (
  python "03_cli\omni_cad_cli.py" --probe
) else if "%~1"=="json" (
  python "03_cli\omni_cad_cli.py" --json
) else (
  python "03_cli\omni_cad_cli.py" --task "%~1"
)
echo.
pause
