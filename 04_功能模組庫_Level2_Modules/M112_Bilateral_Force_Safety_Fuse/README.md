# M112_BILATERAL_FORCE_SAFETY_FUSE_V2_SS (SS-Tier + Arduino 0-5V TMR HIL + 7" HUD Voice Bridge)

## Overview
SS-Tier Bilateral Force Control & Deterministic Safety Fuse Engine (`ISO 26262 ASIL-D` / `DO-254 DAL-A` / `DoD 5220.22-M`).
Includes native Arduino 0-5V 3-channel TMR firmware (`firmware/m112_tmr_3ch_node.ino`) and `HIL_PHYSICAL` serial driver
with zero-latency voice alert push to the 7-Inch Sovereign Touch HUD (`http://127.0.0.1:9091/trigger`).

## Directory Structure
- `docs/SPEC_M112_V2_SS.md`: Four-Charts-One-Table Whitepaper & FMEDA/RTM Matrix
- `diagrams/01~04.mmd`: Standalone Mermaid Architecture, Sequence, State & Boundary Diagrams
- `firmware/m112_tmr_3ch_node.ino`: Arduino 0-5V 3-Channel (A0/A1/A2) 50Hz Median-Filtered Firmware
- `src/kernels/bilateral_impedance_kernel.rs`: Rust Zero-Copy 1.35x Damping & TMR Kernel
- `src/engine/deterministic_fuse_watchdog.rs`: Rust ASIL-D Watchdog & 3-Pass DoD ZDR Wiper
- `src/kernels/kernel_ss.py`: SS-Tier Python Microkernel (TMR Voter, Pre-ZDR Distiller, 3-Pass DoD Wipe)
- `src/runner.py`: Dual-Mode (`SIL_MOCK` / `HIL_PHYSICAL`) Deterministic State Machine
- `src/hil_arduino_tmr_driver.py`: Arduino USB Serial HIL Driver + 7-Inch HUD (`:9091`) Voice Alert Bridge
- `tests/test_closure_ss.py`: Stage 1 White-Box Gate Closure Suite
- `tests/run_test_task_ss.py`: Stage 2 Black-Box Dual-Scenario Chaos & HIL Verification Suite
- `assets/cover_image.png`: Rule 65 1920x1080 (16:9) Official Showcase Cover
- `assets/audit_receipts/`: Chained SHA-256 WORM & ZDR Physical Destruction Receipts
