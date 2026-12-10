# 10_Releases :: Binary Releases & Standalone Bundles
> **PHANTOM GRID :: Alexa+ Autonomous SRE Hub**  
> **Quickstart Solution**: Portable, zero-dependency release bundle built for 60-second judge evaluation.  
> **GitHub Releases**: [https://github.com/jackhu24-ship-it/phantom-grid-alexa-autonomous-sre-hub/releases](https://github.com/jackhu24-ship-it/phantom-grid-alexa-autonomous-sre-hub/releases)

---

## 📦 Bundle Architecture

1. **`phantom-alexa-sre-hub-win64.exe`** (Portable Executable):
   - Embedded standalone Python runtime, FastMCP Server, and FastAPI Web Dashboard.
   - Zero external dependencies: No Python, Node.js, or Docker required on the host system.
   - Dual-Mode Simulator: Embedded mock inference engine allows complete evaluation even without AWS credentials.

2. **`phantom-alexa-sre-hub-portable.zip`** (Cross-Platform Bundle):
   - Includes standalone start scripts (`start_standalone.bat` / `start_standalone.sh`).

---

## 🚀 Judge Quick Start in 60s

1. Double-click `phantom-alexa-sre-hub-win64.exe`.
2. FastMCP server initializes locally at `http://127.0.0.1:8090`.
3. Open browser at `http://127.0.0.1:8090` and interact with the voice simulator!
