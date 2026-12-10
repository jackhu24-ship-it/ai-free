@echo off
setlocal
set HERE=%~dp0
set PYTHONIOENCODING=utf-8
cd /d "%HERE%"
if "%~1"=="" (
  python "03_cli\remotion_cli.py" --schedule "config\schedule_sample.json" --out "render_out"
) else if "%~1"=="test" (
  python "04_tests_and_verification\run_test_task.py"
) else if "%~1"=="json" (
  python "03_cli\remotion_cli.py" --schedule "config\schedule_sample.json" --out "render_out" --json
) else (
  python "03_cli\remotion_cli.py" --schedule "%~1" --out "render_out"
)
echo.
pause
