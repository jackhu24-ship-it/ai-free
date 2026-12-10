# M115_SOVEREIGN_OMNI_AEGIS_V3_SS (Sovereign Full-Stack Force & Safety Aegis)

## Overview
Flagship SS-Tier unification of Bilateral Force Impedance (`1.35x` geometric damping, `<= 1.85 us`),
DO-254 DAL-A Triple Modular Redundancy (TMR) Anti-SEU voting, ISO 26262 ASIL-D FMEDA (`SPFM 99.42%`,
`LFM 94.15%`, `PMHF 4.8 FIT`), `50.00 GB` local VRAM hard circuit breaker with `512 GB` Air-Gapped
Harbor RDMA routing, `8%` Commander Confidence Gate (`< 0.95` HITL lock), Pre-ZDR Sanitized Experience
Distillation (`Zero PII`), and `3-Pass DoD 5220.22-M` physical memory destruction (`0xAA -> 0x55 -> 0x00`).

## Directory Structure
- `docs/SPEC_M115_V3_SS.md`: Complete Four-Charts-One-Table Technical Whitepaper + RTM + FMEDA
- `docs/TABLE_01_DEFENSE_MATRIX.md`: Full-Lifecycle Resource & Defense Matrix
- `diagrams/01~04.mmd`: Standalone Mermaid Architecture, Sequence, State & Boundary Diagrams
- `config/task_spec.yaml`: SS-Tier SLA, FMEDA & Bidirectional RTM Contract
- `firmware/m115_tmr_3ch_node.ino`: Arduino 0-5V 3-Channel (A0/A1/A2) 50Hz Median-Filtered Firmware
- `src/kernels/omni_aegis_kernel.rs`: Rust Zero-Copy <= 1.85us Microkernel
- `src/engine/watchdog_zdr_engine.rs`: Rust ASIL-D Watchdog & 3-Pass DoD ZDR Engine
- `src/kernels/kernel_ss.py`: SS-Tier Python Microkernel (TMR, Air-Gap, Pre-ZDR, 3-Pass DoD)
- `src/runner.py`: Dual-Mode (`SIL_MOCK` / `HIL_PHYSICAL`) Four-Phase Deterministic State Machine
- `src/hil_hud_bridge.py`: Arduino USB Serial HIL Driver + `:9090` Telemetry + `:9091` 7" HUD Bridge
- `tests/test_closure_ss.py`: Stage 1 White-Box 7-Gate Closure Verification Suite
- `tests/run_test_task_ss.py`: Stage 2 Black-Box 600-Cycle Golden + 7-Vector Chaos Stress Runner
- `assets/cover_image.png`: Rule 65 1920x1080 (16:9) Official Showcase Cover
- `assets/audit_receipts/`: Pre-ZDR Distilled Skill Ledger & Chained SHA-256 WORM Vault
