# TABLE_01_DEFENSE_MATRIX :: Full-Stack Resource Allocation, FMEDA Metrics & Hard Gate Defense Matrix
> **Standard Compliance**: ISO 26262 ASIL-D / DO-254 DAL-A / DoD 5220.22-M / LAW-ENG-09  
> **Module ID**: M112_BILATERAL_FORCE_SAFETY_FUSE_V2_SS (OmniAegis SS-Tier Architecture)

| Phase / Dimension | Core Operator & Hardware Interface | Physical & Quantitative SLA Spec | Anti-Pattern Failure Mode | Hard Gate Defense Standard | Damping & Recovery Strategy |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Zero-Trust Ingress** | FormalInvariant & AirGapGuard | Pure ASCII, RFC1918 Private Network Lock, NaN/Inf Interception | Prompt Injection, Public IP Leak, Non-Finite Floats | 100% Static & Runtime Interception with E-STOP Trip | Instantly lock command channel and record fault signature |
| **Phase 2: Redundant Sensing & Compute Routing** | DAL_A_TMR_Voter & HarborRouter | Arduino 3-Channel 0.5V-4.5V, Local 50GB / Harbor 512GB RDMA | Single-Event Upset (SEU), Single Wire Cut, Local VRAM Overflow | TMR majority voting isolates anomalies; Local VRAM <= 50.00 GB | Single anomaly transitions to TMR_SEU_HEALED; Overflow shifts to Harbor or Trips |
| **Phase 3: Microkernel Force & Confidence Gate** | OmniAegisKernelSS (Rust / Python) | Single-cycle latency <= 1.85 us, 1.35x Rigid Damping, Confidence >= 0.95 | Mechanical resonance overshoot, EMI packet drop, Low-confidence rogue action | Latency <= 1.85 us; Confidence < 0.95 triggers HITL_8PCT lock | Enforce 1.35x geometric damping; 4 consecutive frame drops trigger Hardware STO |
| **Phase 4: Experience Distillation & Military Wipe** | PreZDRDistiller & DoD3PassWiper | 3-Pass Wipe (0xAA -> 0x55 -> 0x00), FMEDA SPFM 99.42%, LFM 94.15% | Sensitive trajectory residue, un-distilled recurring pitfalls | Memory Residue == 0.00 MB; PMHF 4.8 FIT < 10.0 FIT | Distill abstract defense rule (Zero PII), then execute 3-pass DoD wipe and issue WORM |
