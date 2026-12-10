# TABLE 01 :: RESOURCE / LICENSE / DEFENSE MATRIX

| Phase | Component | Scope | Failure mode | Hard gate | Damping / recovery |
|:--|:--|:--|:--|:--|:--|
| 1 Ingress | IngressPolicyGuard | engine whitelist, ASCII payload, license flag | non-commercial weights in paid work | commercial_license_verified must be true | immediate block + ZDR on buffer |
| 1 Ingress | OSGate | Darwin detection | oMLX forced on Windows/Linux | host_os == Darwin | graceful bypass, receipt logged |
| 2 Staging | StaticArenaAllocator | fixed 4096B arena | unbounded growth / OOM | vram_gb < 50.0 | VRAMCircuitBreaker trip |
| 3 Compute | TriEngineDispatcher | TTS / LLM / WebRTC | batch congestion, public exposure | 33%/66% checkpoints, lan_direct default | 1.35x damping throttle |
| 4 Governance | DoD3PassZDRAuditor | 0xAA->0x55->0x00 | voice/style buffer or token residue | all-zero assertion + 0.00 MB | force GC + lock output channel |
