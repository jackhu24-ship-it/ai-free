@echo off
setlocal
chcp 65001 >nul

if "%~1"=="" goto usage

set MOD_TARGET=%~1
set CMD_RUN=%~2
if "%CMD_RUN%"=="" set CMD_RUN=python -m pytest

set ROUTING_FILE=%~dp004_\Ҳծw_Level2_Modules\%MOD_TARGET%\routing.yaml
set RUST_RUNNER=%~dp0bin\phantom_sandbox_runner.exe

if not exist "%RUST_RUNNER%" goto use_python
if not exist "%ROUTING_FILE%" goto use_python

echo [ENGINE] Rust Native Ephemeral Sandbox Runner (phantom_sandbox_runner)
"%RUST_RUNNER%" "%ROUTING_FILE%" "%CMD_RUN%"
exit /b %ERRORLEVEL%

:use_python
echo [ENGINE] Python Pipeline (mirror_sandbox_pipeline.py)
python "%~dp0scripts\mirror_sandbox_pipeline.py" --mod "%MOD_TARGET%" --cmd "%CMD_RUN%"
exit /b %ERRORLEVEL%

:usage
echo [PHANToM GRID] Rule 215 Ephemeral Sandbox Pipeline Launcher
echo Usage: sandbox_run.bat ^<MOD_NAME^> "^<COMMAND^>"
exit /b 1
