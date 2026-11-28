# PG-MOD-NEURAL-FEEDBACK: Neural Feedback Synapse & Proprioceptive Reflex Engine

## 1. Architectural Motivation: Closing the Sensory Ataxia Loop
Without an afferent neural feedback loop, autonomous actuators operate in an open-loop
or semi-open-loop fashion, leading to sensory ataxia (severe overshoot, oscillation, or mechanical tear).

PG-MOD-NEURAL-FEEDBACK completes the four-dimensional afferent neural network:
1. Tendon Tension & Proprioceptive Feedback: FOC q-axis current and torque loop feedback.
2. Nociceptive Spinal Reflex Arc: Microsecond hardware overcurrent/overload cut-off (<= 1.85us).
3. Vestibular Balance & Disturbance Feedback: IMU 6-DOF dynamic angular acceleration feedback.
4. Predictive Residual Neural Feedback: e(t) = y(t) - y_hat(t) driving Physics-LoRA on-device learning.

## 2. Directory Structure
```
neural_feedback_synapse/
|-- README.md
|-- config/
|   `-- neural_feedback_config.yaml
|-- spec/
|   `-- whitepaper.md
|-- docs/
|   `-- TABLE_01_DEFENSE_MATRIX.md
|-- diagrams/
|   |-- 01_system_topology.mmd
|   |-- 02_lifecycle_sequence.mmd
|   |-- 03_state_transition.mmd
|   `-- 04_safety_boundaries.mmd
|-- assets/
|   `-- cover_image.png
|-- src/
|   |-- __init__.py
|   |-- runner.py
|   `-- engine/
|       |-- __init__.py
|       `-- neural_feedback_operator.py
`-- tests/
    |-- __init__.py
    |-- run_all_tests.py
    `-- test_closure.py
```

## 3. Key Performance Indicators
- Spinal Nociceptive Reflex: <= 1.85 us (Instant PWM Inhibit)
- Proprioceptive Loop Latency: <= 50.0 us
- Residual Entropy Damping: 1.35x on e(t) > 5%
- Memory Sanitization: 2-Pass ZDR (0xAA -> 0x00), 0.00MB Residual
