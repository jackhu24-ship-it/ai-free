"""
PHANToM Grid - Step 1: External Vehicle Sensor Stream Ingress Adapter
Bridges CAN-FD 64-byte payload and ADC physical chassis sensors into Autonomous Organism.
Computes real-time Kalman physical residual sigma and feeds the MoA Time-Sliced Pipeline.
"""
import time
import math
import struct
from typing import Dict, Any, List, Optional


class VehicleSensorStreamIngress:
    """
    Ingests live CAN-FD (64B) frames & 10-bit MCU ADC sensors.
    Calculates Kalman trajectory residuals and kinematic jitter sigma.
    """

    def __init__(self, sample_rate_hz: float = 1000.0):
        self.sample_rate_hz = sample_rate_hz
        self.dt = 1.0 / sample_rate_hz
        # Kalman filter internal state: [position, velocity]
        self.state_x = [0.0, 0.0]
        self.cov_p = [[1.0, 0.0], [0.0, 1.0]]
        self.process_noise_q = 0.01
        self.measurement_noise_r = 0.05
        self.total_frames_ingested = 0

    def ingest_can_fd_frame(
        self,
        can_id: int,
        payload_64b: bytes,
        so_timestamp_ns: int
    ) -> Dict[str, Any]:
        """
        Parses 64-byte CAN-FD frame (e.g. Steering Angle, Wheel Speed, Accelerometer, Yaw Rate).
        Unpacks physical telemetry and performs Kalman residual evaluation.
        """
        if len(payload_64b) != 64:
            raise ValueError(f"[CAN-FD-ERROR] Invalid payload size {len(payload_64b)}B (Expected 64B)")

        # Unpack physical telemetry from first 24 bytes (IEEE float32)
        # float[0]: steering_angle_rad, float[1]: wheel_speed_mps, float[2]: yaw_rate_rads,
        # float[3]: lateral_accel_g, float[4]: longitudinal_accel_g, float[5]: adc_chassis_voltage
        telemetry = struct.unpack("!6f40s", payload_64b)
        meas_steering = telemetry[0]
        meas_wheel_speed = telemetry[1]
        meas_yaw_rate = telemetry[2]
        meas_lateral_accel = telemetry[3]

        # -----------------------------------------------------------------
        # Kalman Filter Step: State Prediction & Residual Update
        # -----------------------------------------------------------------
        # Prediction: x_k = x_{k-1} + v * dt
        pred_x = self.state_x[0] + self.state_x[1] * self.dt
        pred_v = self.state_x[1]
        pred_cov_00 = self.cov_p[0][0] + self.dt * (self.cov_p[1][0] + self.cov_p[0][1]) + (self.dt ** 2) * self.cov_p[1][1] + self.process_noise_q

        # Measurement Residual: y = z - H * x
        residual = meas_steering - pred_x
        # Residual Covariance: S = H * P * H^T + R
        s = pred_cov_00 + self.measurement_noise_r
        # Normalized Residual Sigma (Mahalanobis distance)
        residual_sigma = abs(residual) / math.sqrt(s)

        # Kalman Gain: K = P * H^T * S^-1
        k_0 = pred_cov_00 / s
        k_1 = (self.cov_p[1][0] + self.dt * self.cov_p[1][1]) / s

        # State Update
        self.state_x[0] = pred_x + k_0 * residual
        self.state_x[1] = pred_v + k_1 * residual
        self.cov_p[0][0] = (1.0 - k_0) * pred_cov_00
        self.cov_p[1][1] = self.cov_p[1][1] + self.process_noise_q

        self.total_frames_ingested += 1

        return {
            "frame_id": self.total_frames_ingested,
            "can_id": hex(can_id),
            "so_timestamp_ns": so_timestamp_ns,
            "steering_angle_rad": round(meas_steering, 4),
            "wheel_speed_mps": round(meas_wheel_speed, 2),
            "yaw_rate_rads": round(meas_yaw_rate, 4),
            "lateral_accel_g": round(meas_lateral_accel, 4),
            "kalman_residual_sigma": round(residual_sigma, 3),
            "is_physical_anomaly": residual_sigma >= 3.0
        }
