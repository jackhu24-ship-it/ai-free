@echo off
title PHANToM Grid :: Tri-Brain Autonomous Nexus Bootloader
echo ============================================================================
echo [PHANToM GRID] IGNITING TRI-BRAIN AUTONOMOUS NEXUS (RUST + OLLAMA + CLOUD)
echo ============================================================================

:: 1. Optional: Set your Paid Cloud Gemini API Key here (or keep in Windows System Env)
if "%GEMINI_API_KEY%"=="" (
    echo [WARN] GEMINI_API_KEY not found in env. Cloud bridge will use Offline Deterministic Audit.
) else (
    echo [GREEN] PAID CLOUD GEMINI API KEY DETECTED.
)

:: 2. Verify Free Cloud Mother Repo (G:\ SSOT handoff.md)
if exist "G:\我的雲端硬碟\260803_opencode\handoff.md" (
    echo [GREEN] FREE CLOUD SSOT CONNECTED: G:\我的雲端硬碟\260803_opencode\handoff.md
) else (
    echo [WARN] G:\ Drive not mounted yet. Local mirror handoff fallback armed.
)

:: 3. Boot Local Ollama Engine if not already running on 127.0.0.1:11434
curl -s http://127.0.0.1:11434/api/tags >nul 2>&1
if %errorlevel% neq 0 (
    echo [BOOT] Starting Local Ollama Inference Engine in background...
    start "" /B ollama serve
    timeout /t 2 /nobreak >nul
) else (
    echo [GREEN] LOCAL OLLAMA ENGINE ALREADY ONLINE (127.0.0.1:11434).
)

:: 4. Boot Local Telemetry & 50GB VRAM Guard (Rust Kernel on :9090) if binary exists
set "VRAM_GUARD_EXE=C:\Users\user\mirror_sandbox\MOD_TELEMETRY_VRAM_GUARD\target\release\mod_telemetry_vram_guard.exe"
if exist "%VRAM_GUARD_EXE%" (
    curl -s http://127.0.0.1:9090/telemetry/status >nul 2>&1
    if %errorlevel% neq 0 (
        echo [BOOT] Starting Rust 50GB VRAM Guard & Telemetry Hub (:9090)...
        start "" /B "%VRAM_GUARD_EXE%"
    ) else (
        echo [GREEN] RUST 50GB VRAM GUARD ALREADY ONLINE (:9090).
    )
)

:: 5. Boot PG-MOD-39-SS-TIER Autonomous State Bus & Multi-AI Relay Daemon (:9091)
cd /d "C:\Users\user\mirror_sandbox\state_queue_daemon"
curl -s http://127.0.0.1:9091/status >nul 2>&1
if %errorlevel% neq 0 (
    echo [BOOT] Launching Autonomous Multi-AI State Bus & Relay Nexus (:9091)...
    start "PHANToM_Nexus_Daemon" /MIN python "src\autonomous_nexus_service.py"
) else (
    echo [GREEN] AUTONOMOUS NEXUS DAEMON ALREADY ONLINE (:9091/hud).
)

:: 6. Launch 7-Inch Sovereign Touch HUD in Frameless App Mode (100% viewport)
where msedge >nul 2>&1
if %errorlevel%==0 (
    start "" msedge --app=http://127.0.0.1:9091/hud --window-size=1024,600
) else (
    start "" chrome --app=http://127.0.0.1:9091/hud --window-size=1024,600
)

echo ============================================================================
echo [ALL SYSTEMS ARMED] 92%% Full-Autonomy Relay Active | 8%% Sovereign Gate Locked
echo ============================================================================
timeout /t 2 /nobreak >nul
exit /b 0
