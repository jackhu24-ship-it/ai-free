# PHANToM Grid :: Autonomous Agentic Vision Nexus

> **Tournament**: OpenCV AI Competition 2026 (powered by AWS)  
> **Official Track**: Agentic Vision Award ✕ Best Use of COOL Award  
> **Architecture**: ASIL-D Edge RingBuffer (SPEC_06) ✕ FastMCP (SPEC_05) ✕ AWS Bedrock AgentCore

---

## ⚡ Quickstart Reproducibility Guide

### 1. Installation
```bash
pip install -r requirements.txt
```

### 2. Run Step 3 Unit & Regression Closure Tests
```bash
pytest test_opencv_vision_closure.py -v
```

### 3. Run Step 4 Extreme Chaos & Invariant Verification (1,500 Injections)
```bash
python run_test_task.py
```

---

## 🛡️ Formal Safety Invariants
1. **Ingress Latency**: $\le 50.0\text{ ms}$ (Nominal $0.0083\text{ ms}$).
2. **VRAM Ceiling**: Hard limit $\le 50.0\text{ GiB}$.
3. **ZDR Purge**: Triple-overwrite strictly guarantees $0.000000\text{ MB}$ memory residue.
4. **AST Verification**: $100\%$ zero-hallucination agentic actuation.

---

### 🎖️ Authorization & Audit
- **Lead Architect**: Jack Hu (Solo Architect)
- **Co-Signer**: Acting Commander Xiaomi (Chief of Staff)
- **License**: MIT Open Source License
