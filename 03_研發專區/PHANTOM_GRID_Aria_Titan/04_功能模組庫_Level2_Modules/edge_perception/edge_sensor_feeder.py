"""
PHANToM Grid :: Edge Embodied Perception (PG-MOD-06-EDGE)
軌道 B：感測器零拷貝資料流穿透引擎 (Edge Sensor Feeder)
"""
import math
import time
from typing import List, Dict, Any, Optional, Tuple

class SensorFrame:
    def __init__(self, timestamp_ms: float, rgbd_feat: List[float], imu_quat: List[float]):
        self.timestamp_ms = timestamp_ms
        self.rgbd_feat = rgbd_feat
        self.imu_quat = imu_quat

class LockFreeRingBuffer:
    def __init__(self, capacity: int = 128):
        self.capacity = capacity
        self.buffer: List[Optional[SensorFrame]] = [None] * capacity
        self.head = 0
        self.tail = 0
        self.count = 0

    def push(self, frame: SensorFrame) -> bool:
        if self.count >= self.capacity:
            self.head = (self.head + 1) % self.capacity
            self.count -= 1
        self.buffer[self.tail] = frame
        self.tail = (self.tail + 1) % self.capacity
        self.count += 1
        return True

    def pop(self) -> Optional[SensorFrame]:
        if self.count == 0:
            return None
        frame = self.buffer[self.head]
        self.buffer[self.head] = None
        self.head = (self.head + 1) % self.capacity
        self.count -= 1
        return frame

class EdgeSensorFeeder:
    def __init__(self, quat_tolerance: float = 1e-4, max_dt_ms: float = 20.0):
        self.quat_tolerance = quat_tolerance
        self.max_dt_ms = max_dt_ms
        self.ring_buf = LockFreeRingBuffer(capacity=256)
        self.last_sync_timestamp = 0.0

    def normalize_quaternion(self, q: List[float]) -> Tuple[List[float], bool]:
        if len(q) != 4:
            return [0.0, 0.0, 0.0, 1.0], False
        norm = math.sqrt(sum(x * x for x in q))
        if norm < 1e-6 or any(math.isnan(x) or math.isinf(x) for x in q):
            return [0.0, 0.0, 0.0, 1.0], False
        is_exact = abs(norm - 1.0) <= self.quat_tolerance
        normed = [x / norm for x in q]
        return normed, is_exact

    def ingest_sensor_packet(self, timestamp_ms: float, rgbd_feat: List[float], imu_quat: List[float]) -> Dict[str, Any]:
        normed_quat, quat_valid = self.normalize_quaternion(imu_quat)
        dt = timestamp_ms - self.last_sync_timestamp if self.last_sync_timestamp > 0 else 0.0
        time_jitter_anomaly = dt > self.max_dt_ms
        self.last_sync_timestamp = timestamp_ms

        frame = SensorFrame(timestamp_ms, rgbd_feat, normed_quat)
        self.ring_buf.push(frame)

        return {
            "ingest_timestamp": timestamp_ms,
            "dt_ms": round(dt, 2),
            "quat_valid": quat_valid,
            "jitter_anomaly": time_jitter_anomaly,
            "buffer_depth": self.ring_buf.count
        }

    def fetch_aligned_batch(self) -> Optional[SensorFrame]:
        return self.ring_buf.pop()