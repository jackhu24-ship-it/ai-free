# PHANToM Grid :: PG-MOD-93-POE-NET-SENTINEL (V3-SS Flagship)

Sovereign V3-SS PoE Power Budget, LAN/VLAN Camera Isolation & Cable Degradation Sentinel (Legacy Alias `PG-MOD-49-POE-NET-SENTINEL-V3-SS`):
- IEEE 802.3af/at/bt (15.4W / 30W / 90W) & 25kOhm PD Signature Resistance Gate (23.75..26.25 kOhm)
- 120.0W PoE Power Budget Arbitrator (>=80% Warning + 1.35x Top-K Port Shedding, <=100m Cable Rate-Degradation Guard)
- Strict Camera VLAN vs Host/Internet VLAN Isolation Gate
- DO-254 DAL-A TMR 3-Channel SEU Voting + Miner S^3 Hysteresis (D>=0.70/0.55/0.92) + 50.0 GB VRAM Breaker
- 8% Sovereign HITL Gate (<0.95) + OpenUSD (.usda) Rack Topology Export + JSON-RPC 2.0 Stdio MCP + 3-Pass DoD ZDR (0.00 MB, Zero-IP/MAC Leak)

## Verification
```powershell
python tests\test_closure_v3_ss.py
python tests\run_test_task_v3_ss.py
```
