"""
PHANToM Grid - PG-MOD-44-ARDUINO-CAN-BRIDGE: Two-Stage Black-Box Sandbox Stress Test
Stage 1: 20 Golden Cycles (10 Arduino 0-5V Ratiometric + 10 CAN Bus Frames)
Stage 2: 4 Hardware Chaos Fault Injections:
  - Chaos 1: Sensor Wire Cut / Short to GND (0.10V < 0.25V) -> SHORT_TO_GND_OR_OPEN + 1.35x Damping
  - Chaos 2: Sensor Short to 5V Battery (4.90V > 4.75V) -> SHORT_TO_5V + 1.35x Damping
  - Chaos 3: Dual-Channel Pedal Mismatch (Ch1=3.5V, Ch2=1.0V) -> DUAL_CH_MISMATCH
  - Chaos 4: CAN Bus-Off Fault -> CAN_BUS_OFF + 0.00MB ZDR Purge
Pure ASCII Compliant per Section 3.4.24.
"""
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))
from unified_hal_bridge import ArduinoCanUnifiedBridge


def run_arduino_can_sandbox_tests():
    bridge = ArduinoCanUnifiedBridge()

    # Stage 1: 20 Golden Cycles (10 Arduino 5V + 10 CAN Bus)
    for i in range(10):
        # 2.50V on 10-bit ADC (~512 counts) -> 50.0% physical value
        frame_ard = bridge.decode_arduino_adc(adc_ch1=512, adc_ch2=256, adc_bits=10)
        assert frame_ard.valid is True and frame_ard.fault_code == "OK"
        assert 49.5 <= frame_ard.physical_value <= 50.5

        # CAN ID 0x123 payload 0x01F4 (500 * 0.1 = 50.0 Nm)
        frame_can = bridge.decode_can_frame(can_id=0x123, data_bytes=b"\x01\xF4\x00\x00")
        assert frame_can.valid is True and frame_can.physical_value == 50.0

    # Stage 2: 4 Hardware Chaos Injections
    c1 = bridge.decode_arduino_adc(adc_ch1=20)    # ~0.098V (< 0.25V)
    assert not c1.valid and c1.fault_code == "SHORT_TO_GND_OR_OPEN" and c1.damping_scalar == 1.35

    c2 = bridge.decode_arduino_adc(adc_ch1=1005)  # ~4.907V (> 4.75V)
    assert not c2.valid and c2.fault_code == "SHORT_TO_5V" and c2.damping_scalar == 1.35

    c3 = bridge.decode_arduino_adc(adc_ch1=716, adc_ch2=204)  # 3.5V vs 1.0V mismatch
    assert not c3.valid and c3.fault_code == "DUAL_CH_MISMATCH"

    c4 = bridge.decode_can_frame(can_id=0x123, data_bytes=b"", bus_off=True)
    assert not c4.valid and c4.fault_code == "CAN_BUS_OFF"

    buf = bytearray(b"RAW_SENSOR_BUFFER")
    res = bridge.push_to_phantom_nexus(c1, buf)
    assert res["zdr_residual_mb"] == 0.00 and all(b == 0 for b in buf)

    print("[ PG-MOD-44 ARDUINO-5V & CAN-BUS DUAL-MODE SANDBOX TESTS 100% PASS - ZDR 0.00MB ]")


if __name__ == "__main__":
    run_arduino_can_sandbox_tests()
