# Table 1: Full-Lifecycle Resource Allocation & Defense Matrix (M115_V3_SS)

| Execution Phase | Core Operator / Interface | Physical & Quantitative SLA | Fatal Anti-Pattern | Hard Gate Standard | Damping & Self-Healing |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Zero-Trust Ingress** | `FormalInvariant & AirGapGuard` | Pure ASCII, RFC1918 LAN lock, Finite kinematics | Prompt injection, Public IP exfiltration, NaN/Inf | 100% static/runtime block + immediate E-STOP | Lock ingress & log fault signature |
| **Phase 2: TMR & Compute Router** | `DAL_A_TMR_Voter & HarborRouter` | Arduino 3-Ch `0.5-4.5V`, Local `50GB` / Harbor `512GB` | SEU bit-flip, single-wire cut, local VRAM surge | TMR heals single-ch fault; Local `VRAM <= 50.00 GB` | Enter `TMR_SEU_HEALED` or route to Harbor RDMA |
| **Phase 3: Microkernel & 8% Gate** | `OmniAegisKernelSS (Rust/Py)` | Cycle latency `<= 1.85 us`, `1.35x` damping, Conf `>= 0.95` | Mechanical resonance, EMI drop, low-conf action | `Latency <= 1.85 us`; `< 0.95` locks `HITL_8PCT` | Enforce `1.35x` damping; 4 missed frames trip STO |
| **Phase 4: Distill & DoD ZDR** | `PreZDRDistiller & DoD3PassWiper` | `3-Pass (0xAA->0x55->0x00)`, FMEDA `SPFM 99.42%` | Sensitive RAM residue, repeated unlearned faults | Memory residue `== 0.00 MB`; `PMHF 4.8 FIT < 10` | Distill Zero-PII rule then 3-Pass wipe + WORM |
