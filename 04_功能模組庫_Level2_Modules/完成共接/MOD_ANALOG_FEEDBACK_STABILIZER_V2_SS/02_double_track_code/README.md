# 02_double_track_code :: where the code actually lives

The kernel imports its ZDR helper by plain module name, so both files stay in
`src/` instead of being split across drawers.

| Layer | File | Role |
| :--- | :--- | :--- |
| outer shell | `src/analog_feedback_kernel.py` | `AnalogFeedbackStabilizerSS`, four-phase orchestration, critic checkpoints, damping |
| front end | `src/sensor_0_5v_conditioner.py` | 0-5 V scaling and clamping used by the sample path |
| governance | `src/zdr_audit.py` | `guard_finite`, `VramProbe`, 3-pass `ZdrVault` with byte scan |

The gate in `04_tests_and_verification/run_test_task.py` imports these exact
files, so the numbers in the cover and README come from the same code that runs
here.
