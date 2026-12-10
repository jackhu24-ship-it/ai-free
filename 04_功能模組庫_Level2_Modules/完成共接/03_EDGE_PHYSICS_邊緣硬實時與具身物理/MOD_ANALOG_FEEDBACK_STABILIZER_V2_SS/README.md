# MOD_ANALOG_FEEDBACK_STABILIZER_V2_SS

Negative-feedback loop stabilisation for analog front ends, computed rather
than asserted.

> Every number in the report comes from a solved equation on the supplied
> spec, or from a real byte scan after the wipe. If the host cannot measure
> VRAM, the report says so instead of inventing a figure.

---

## 1. Problem

An analog sensor front end drifts for three reasons that are easy to hide and
expensive to miss:

1. **Bias headroom.** The Q-point sits too close to a rail, so a small signal
   excursion clips and the downstream model learns a distorted mapping.
2. **Phase margin.** A two-pole loop with insufficient PM oscillates; the
   oscillation is often dismissed as "noise" in a software-only harness.
3. **Miller multiplication.** The effective input capacitance is `C * (1 + A)`,
   which pushes the dominant pole down and the bandwidth collapses without any
   component value being changed.

`analog_feedback_kernel.py` solves all three from the declared spec and applies
1.35x damping when a checkpoint is unsafe, so the loop is not allowed to run
past a critic with a known-marginal Q-point.

## 2. What is actually computed

| Quantity | Method |
| :--- | :--- |
| Closed-loop gain | `A_cl = A_ol / (1 + A_ol * beta)` in linear domain |
| Dominant pole | `f_p1 = GBW / A_ol` |
| Miller multiplier | `1 + A_ol` |
| Effective Miller capacitance | `C_miller * (1 + A_ol)` |
| Second pole | declared, or derived from load capacitance |
| Unity-gain frequency | bisection on `|T(jw)| = 1` over the two-pole loop gain |
| Phase margin | `180 + arg(T(jw_u))` in degrees |
| Q-point margin | distance from `v_bias` to the nearer rail, `min(v_bias, vcc - v_bias)` |
| Clipping events | count of output samples outside `[0, vcc]` |

The unity-gain solve is a real bisection: the loop gain magnitude is evaluated
at each midpoint and the bracket is narrowed until the tolerance is met. There
is no lookup table and no closed-form approximation pretending to be a solve.

## 3. Checkpoints and damping

The critic checkpoints run at 33% and 66% of the sample stream:

* `phase_margin_deg < required_pm_deg` -> damp
* `q_point_warning` (margin below the safe fraction of `vcc`) -> damp
* any `clipping_events > 0` -> damp

Damping is `1.35x` applied to the gain path and recorded in
`damping_applied` together with the reason list, so a reviewer can see *why*
the loop was slowed rather than just that it was.

## 4. Honesty boundaries

| Claim | Rule |
| :--- | :--- |
| `HIL_PHYSICAL` | requires a `measurement_source` callable; without one the kernel raises `AnalogHilError` rather than synthesising samples |
| VRAM | NVML probe; absent -> `measured: false`, `used_gb: null` |
| ZDR | 3 passes `0xAA -> 0x55 -> 0x00`, residual counted byte by byte |
| Distilled skill | all identifiers stripped; only pattern, ratios and counts survive |

`SIL_MOCK` exists because a software harness has no sensor attached. It is
labelled as such in every report; it is never presented as measured silicon.

## 5. Verification

```bash
python 04_tests_and_verification/run_test_task.py
```

Measured: 45 checks, 45 passed, 9 cases, verdict `PASS`.

The suite asserts that:

* PM decreases as the second pole moves down (physical monotonicity),
* Miller multiplication increases effective capacitance monotonically,
* a rail-adjacent bias raises `q_point_warning`,
* clipping is counted, not clamped away silently,
* a 3-way pole collapse triggers damping,
* `HIL_PHYSICAL` without a source raises,
* `bool` / `str` / `NaN` are rejected at ingress,
* the ZDR scan finds zero residual bytes.

## 6. CLI

```bash
python 03_cli/analog_stabilizer_cli.py --spec config/sample_spec.json
python 03_cli/analog_stabilizer_cli.py --spec config/sample_spec.json --json
```

Or on Windows: `launch_analog.bat`

## 7. Drawers

```
01_Specs/                  specification + Table 01 defense matrix
03_cli/                    command line entry point
04_tests_and_verification/ Gate 1 + Gate 2 harness
assets/                    cover image, receipts
config/                    sample spec
diagrams/                  01 topology, 02 sequence, 03 state, 04 boundary
docs/                      rendered Table 01
src/                       kernel, 0-5V conditioner, zdr vault
```
