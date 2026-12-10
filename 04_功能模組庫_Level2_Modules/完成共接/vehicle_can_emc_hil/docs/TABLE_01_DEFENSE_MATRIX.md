# Defense Matrix: Automotive CAN-FD & EMC HIL Protection Profile

| Safety Vector | Normative Threshold | Failure Mode Trigger | Automated Remediation Action | ASIL Class | Verification Test |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **SRAM Execution Latency** | $\le 1.85\,\mu\text{s}$ | Jitter $> 1.85\,\mu\text{s}$ | Lock memory page (`mlockall`), boost priority to `SCHED_FIFO 63` | ASIL-D | `test_closure.py::test_latency` |
| **CAN Differential Voltage** | Dominant: $2.0\,\text{V} \pm 0.5\,\text{V}$<br>Recessive: $0.0\,\text{V} \pm 0.05\,\text{V}$ | Line short to GND / VCC or open circuit | Isolate bus transceiver, trigger degraded single-wire fallback | ASIL-D | `test_closure.py::test_differential_integrity` |
| **EMC Surge (ISO 7637-2)** | Pulse 1 ($-100\,\text{V}$), Pulse 2a ($+50\,\text{V}$), Pulse 3a/b ($\pm 150\,\text{V}$) | Voltage clamp breakdown or continuous ringing | Clamping via TVS diode array, engage $1.35\times$ damping filter | ASIL-D | `run_test_task.py::test_emc_surge_resilience` |
| **BCI Noise (ISO 11452-4)** | $100\,\text{mA}$ injection ($1\,\text{MHz}\sim 400\,\text{MHz}$) | Signal-to-Noise Ratio (SNR) $< 12\,\text{dB}$ | Common-Mode Choke filtering, dynamic bit sample point adjustment | ASIL-D | `run_test_task.py::test_bci_noise_suppression` |
| **Hardware Watchdog** | $50\,\text{ms}$ bidirectional tick | Heartbeat missed $> 50\,\text{ms}$ | Trip physical safety relay to Limp-Home / Safe-State | ASIL-D | `test_closure.py::test_watchdog_timeout` |
| **Host VRAM Consumption** | $\le 50.0\,\text{GB}$ | Memory leak $\ge 50.0\,\text{GB}$ | Instantaneous process E-STOP, SIGKILL child contexts | ASIL-D | `test_closure.py::test_vram_hard_breaker` |
| **ZDR Memory Cleansing** | $0.00\,\text{MB}$ residual | Unzeroed frame buffer | 2-Pass ZDR (`0xAA` $\rightarrow$ `0x00`) with memory fence | ASIL-D | `test_closure.py::test_zdr_zero_residual` |
