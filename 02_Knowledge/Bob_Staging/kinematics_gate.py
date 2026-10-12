"""
kinematics_gate.py — Physical Plausibility Interlock.

Validates incoming vehicle telemetry by cross-checking CAN-bus speed data
against an IMU accelerometer reading and battery voltage.

Tolerance constants are derived from automotive safety margins:
  * 0.8 G ≈ 7.84 m/s²  (maximum plausible longitudinal acceleration delta)
  * 11.5 V              (minimum nominal 12 V system voltage under load)
  * 40.0 km/h           (speed threshold above which electrical anomaly check applies)
"""
from __future__ import annotations

_KMH_TO_MS: float = 1.0 / 3.6          # 1 km/h expressed in m/s
_ACCEL_TOLERANCE_MS2: float = 7.84      # 0.8 G
_MIN_BATTERY_VOLT: float = 11.5         # volts
_SPEED_ELECTRICAL_THRESHOLD_KMH: float = 40.0


class PhysicalPlausibilityGate:
    """Stateful gate that validates each telemetry sample against the previous one.

    Parameters
    ----------
    sample_interval_s:
        Expected time between consecutive samples in seconds.  Defaults to
        0.1 s (10 Hz sensor loop).
    """

    def __init__(self, sample_interval_s: float = 0.1) -> None:
        if sample_interval_s <= 0:
            raise ValueError("sample_interval_s must be positive")
        self._dt: float = sample_interval_s
        self._last_speed_ms: float | None = None

    # ------------------------------------------------------------------
    # Core validation
    # ------------------------------------------------------------------

    def verify_kinematics(
        self,
        can_speed_kmh: float,
        imu_accel_z_ms2: float,
        battery_volt: float,
    ) -> bool:
        """Validate one telemetry frame.

        Parameters
        ----------
        can_speed_kmh:
            Vehicle speed reported by the CAN bus (km/h).
        imu_accel_z_ms2:
            Forward/longitudinal acceleration from the IMU (m/s²).
        battery_volt:
            Battery bus voltage (V).

        Returns
        -------
        bool
            ``True`` when the sample passes all checks.

        Raises
        ------
        ValueError
            On kinematics mismatch (``"[PHYSICS BREACH]: Kinematics mismatch"``)
            or electrical anomaly (``"[PHYSICS BREACH]: Electrical anomaly"``).
        """
        current_speed_ms = can_speed_kmh * _KMH_TO_MS

        if self._last_speed_ms is not None:
            calc_accel = (current_speed_ms - self._last_speed_ms) / self._dt
            if abs(calc_accel - imu_accel_z_ms2) > _ACCEL_TOLERANCE_MS2:
                raise ValueError("[PHYSICS BREACH]: Kinematics mismatch")

        if can_speed_kmh > _SPEED_ELECTRICAL_THRESHOLD_KMH and battery_volt < _MIN_BATTERY_VOLT:
            raise ValueError("[PHYSICS BREACH]: Electrical anomaly")

        self._last_speed_ms = current_speed_ms
        return True
