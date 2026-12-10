# MOD_ANALOG_FEEDBACK_STABILIZER_V2_SS

**Two-pole negative-feedback stabiliser with rail, phase-margin and Miller
guards.** Domain: `EDGE_PHYSICS` | Tier: SS (V2) | Mode: `SIL_MOCK` by default,
`HIL_PHYSICAL` only with a real measurement source.

---

## 1. Scope

This module stabilises an analog sensor front end before any downstream model
consumes its signal. It answers three questions numerically, per run:

1. Is the quiescent point far enough from both rails that the expected swing
   will not clip?
2. Given the declared open-loop gain, GBW, feedback factor, Miller capacitance
   and second pole, what is the phase margin at unity gain?
3. If margin or headroom is marginal, by how much is the loop slowed, and why?

## 2. Ingress contract

Required numeric keys, all validated through `guard_finite`:

| Key | Meaning | Unit |
| :--- | :--- | :--- |
| `vcc` | single supply rail | V |
| `v_bias` | quiescent bias point | V |
| `open_loop_gain_db` | open-loop voltage gain | dB |
| `gbw_hz` | gain-bandwidth product | Hz |
| `feedback_beta` | feedback factor | - |
| `miller_cap_pf` | physical Miller capacitance | pF |

Optional: `second_pole_hz`, `required_pm_deg` (default 45), `load_cap_pf`.

Rejected at ingress with `AnalogSpecError`: missing key, `bool` where a number
is required, string numeric, `NaN`, `Inf`. A missing key is never defaulted to
zero, because a zeroed GBW would produce a plausible-looking but meaningless PM.

## 3. Solved quantities

```
A_ol      = 10 ** (open_loop_gain_db / 20)
A_cl      = A_ol / (1 + A_ol * beta)
f_p1      = gbw_hz / A_ol                    dominant pole
M_miller  = 1 + A_ol                         Miller multiplier
C_eff     = miller_cap_pf * M_miller         effective input capacitance
T(s)      = A_ol / ((1 + s/w_p1) * (1 + s/w_p2))
w_u       = bisection root of |T(jw)| = 1
PM        = 180 + arg(T(jw_u))               degrees
h_q       = min(v_bias, vcc - v_bias)        Q-point headroom to nearer rail
```

The bisection is bounded to `[1 Hz, 1 THz]` with a relative tolerance; if the
bracket does not contain a sign change the kernel raises rather than returning
a fabricated frequency.

## 4. Critic checkpoints

| Checkpoint | Fraction of samples | Action |
| :--- | :--- | :--- |
| C1 | 0.33 | evaluate PM, Q-point, clipping |
| C2 | 0.66 | re-evaluate; escalate damping reason list |

Damping factor is `1.35`. Each checkpoint records its measured PM, headroom and
clip count so the escalation is auditable.

## 5. Governance

* **ZDR**: 3 passes `0xAA -> 0x55 -> 0x00` over the registered float buffers,
  then a byte scan. `residual_mb` is the scan result.
* **Pre-ZDR distillation**: a sanitised rule record (pattern name, PM bucket,
  damping factor, Q-point warning flag) is written before the wipe. No sample
  values, no device identifiers.
* **VRAM**: NVML probe; if absent, `measured: false` and `used_gb: null`.
* **HIL**: `HIL_PHYSICAL` without a `measurement_source` raises
  `AnalogHilError`. Refusing to synthesise physical data is a feature.

## 6. Measured results on the build host

| Item | Value |
| :--- | :--- |
| Gate 1 + Gate 2 | 45 checks / 45 passed / 9 cases / PASS |
| ZDR passes | 3 (`0xAA`, `0x55`, `0x00`) |
| ZDR residual | 0.00 MB (byte scan) |
| VRAM | `UNAVAILABLE` (no NVML on host) |
| Mode | `SIL_MOCK` with declared samples |

## 7. Applicability boundary

The kernel models a two-pole voltage-feedback loop. It is not a transistor-level
simulator and does not claim slew-rate, thermal drift or noise-figure accuracy.
Those require `HIL_PHYSICAL` with a real measurement source, which the module
refuses to fabricate.
