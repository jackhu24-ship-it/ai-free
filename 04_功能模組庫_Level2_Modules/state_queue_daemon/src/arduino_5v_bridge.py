"""
PHANToM Grid - Arduino USB Serial (0-5V Sensor) to Nexus & 7-Inch HUD Bridge
Performs 0.5V-4.5V Guard-Band Short/Open Diagnosis and forwards live telemetry
to http://127.0.0.1:9091/trigger without needing a CAN transceiver board.
Pure ASCII Compliant per Section 3.4.24.
"""
import json
import time
import urllib.request
from typing import Any, Dict

COM_PORT = "COM3"       # Change to your Arduino COM port (e.g., COM3, COM4)
BAUD_RATE = 115200
NEXUS_URL = "http://127.0.0.1:9091/trigger"


def decode_5v_ratiometric(
    adc_raw: int,
    adc_bits: int = 10,
    v_ref: float = 5.0,
    phys_min: float = 0.0,
    phys_max: float = 100.0,
) -> Dict[str, Any]:
    max_counts = (1 << adc_bits) - 1
    voltage = (max(0, min(max_counts, adc_raw)) / max_counts) * v_ref

    if voltage < 0.25:
        return {
            "valid": False,
            "fault": "SHORT_TO_GND_OR_OPEN",
            "voltage_v": round(voltage, 3),
            "phys_val": 0.0,
            "damping": 1.35,
        }
    if voltage > 4.75:
        return {
            "valid": False,
            "fault": "SHORT_TO_5V",
            "voltage_v": round(voltage, 3),
            "phys_val": 0.0,
            "damping": 1.35,
        }

    clamped = max(0.5, min(4.5, voltage))
    phys_val = phys_min + ((clamped - 0.5) / 4.0) * (phys_max - phys_min)
    return {
        "valid": True,
        "fault": "OK",
        "voltage_v": round(voltage, 3),
        "phys_val": round(phys_val, 2),
        "damping": 1.0,
    }


def run_arduino_bridge(com_port: str = COM_PORT, baud_rate: int = BAUD_RATE) -> None:
    import serial  # pip install pyserial

    print(f"[ARDUINO-BRIDGE] Connecting to {com_port} @ {baud_rate} bps...")
    with serial.Serial(com_port, baud_rate, timeout=1.0) as ser:
        time.sleep(2.0)  # Wait for Arduino auto-reset
        last_push = 0.0
        while True:
            line = ser.readline().decode("ascii", errors="ignore").strip()
            if not line.startswith("{"):
                continue
            pkt = json.loads(line)
            decoded = decode_5v_ratiometric(pkt["adc_ch1"], pkt.get("adc_bits", 10))
            print(
                f"[LIVE-5V] V={decoded['voltage_v']}V | Val={decoded['phys_val']} | "
                f"Status={decoded['fault']}"
            )

            # Push to PHANToM Grid 7-Inch HUD & State Bus every 1.0s (or immediately on fault)
            now = time.time()
            if not decoded["valid"] or (now - last_push >= 1.0):
                last_push = now
                payload = {
                    "task_id": f"ARD-5V-{int(now * 1000)}",
                    "module_id": "PG-MOD-SENSOR-ARDUINO",
                    "source_brain": "ARDUINO_USB_ADC",
                    "metrics": {
                        "sensor_voltage_v": decoded["voltage_v"],
                        "physical_value": decoded["phys_val"],
                        "fault_signature": decoded["fault"],
                        "damping_scalar": decoded["damping"],
                        "vram_peak_mb": 16400.0,
                    },
                }
                req = urllib.request.Request(
                    NEXUS_URL,
                    data=json.dumps(payload).encode("utf-8"),
                    headers={"Content-Type": "application/json"},
                    method="POST",
                )
                try:
                    urllib.request.urlopen(req, timeout=0.5).read()
                except Exception:
                    pass


if __name__ == "__main__":
    run_arduino_bridge()
