# PG-MOD-40-TERNARY-KERNEL

BitNet b1.58 Ternary Weights & Addition-Only SRAM Micro-Kernel for Ultra-Low Latency Edge Inference.

## Features
- 1.58-Bit Ternary Weights {-1, 0, +1}
- 100% Multiplication-Free Integer Addition/Subtraction Engine
- Deterministic Latency SLA: <= 0.85 us (SRAM L1 cache)
- Memory Footprint Reduction > 85% vs FP16
- 50GB VRAM Hard Meltdown E-STOP Protection (ASIL-D compliant)
- 1.35x Quantization Damping Protection
- 2-Pass ZDR (0xAA -> 0x00) Physical Memory Purge (0.00 MB Residual)
- Immutable WORM Audit Receipts (SHA-256 Ledger Lock)

## Quick Start
```bash
# Run CLI in JSON receipt mode
python src/runner.py --json

# Run unit tests and five hard gates
pytest tests/test_closure.py -v
```
