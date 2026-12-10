"""TGB-911745 PIC18F25K80 Extra CAN RX (0x200) & ZLG USBCAN Echo (0x201) Verifier.

Modes:
  1. --simulate : Offline SIL verification of PIC18F25K80 11-bit SIDH/SIDL packing,
                  RXF0 (0x100) / RXF1 (0x200) filter routing, and TXB1 (0x201) Echo loopback.
  2. --live     : Real python-can bus test (e.g. ZLG USBCAN / Canalyst-II / PCAN at 500 kbps).
"""
from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass
from typing import List, Optional, Tuple


def pack_pic18_sid(can_id: int) -> Tuple[int, int]:
    """Pack 11-bit Standard CAN ID into PIC18F25K80 (SIDH, SIDL)."""
    if not (0 <= can_id <= 0x7FF):
        raise ValueError(f"11-bit standard CAN ID out of range: {hex(can_id)}")
    return (can_id >> 3) & 0xFF, (can_id & 0x07) << 5


def unpack_pic18_sid(sidh: int, sidl: int) -> int:
    """Unpack PIC18F25K80 (SIDH, SIDL) back to 11-bit Standard CAN ID."""
    return ((sidh & 0xFF) << 3) | ((sidl >> 5) & 0x07)


@dataclass
class CANFrame:
    arb_id: int
    data: List[int]


class PIC18ECANMode0Sim:
    """Bit-accurate SIL model of TGB-911745 ECAN Mode 0 RXB0/RXF0/RXF1 + TXB1 Echo."""

    def __init__(self, rx_ext_id: int = 0x200, echo_tx_id: int = 0x201):
        self.rxf0_sid = pack_pic18_sid(0x100)
        self.rxf1_sid = pack_pic18_sid(rx_ext_id)
        self.rxf2_sid = pack_pic18_sid(0x069)
        self.txb1_sid = pack_pic18_sid(echo_tx_id)
        self.gear_register = 0
        self.speed_low = 0
        self.speed_high = 0
        self.ext_can_data = [0] * 8
        self.ext_can_dlc = 0
        self.ext_can_rx_flag = False

    def receive(self, frame: CANFrame) -> Optional[CANFrame]:
        sid = pack_pic18_sid(frame.arb_id)
        if sid == self.rxf0_sid:
            # RXF0 -> FILHIT0=0 -> Gear (Byte 3)
            if len(frame.data) > 3:
                self.gear_register = frame.data[3]
            return None
        if sid == self.rxf1_sid:
            # RXF1 -> FILHIT0=1 -> Capture 8 bytes + immediate TXB1 Echo
            self.ext_can_dlc = len(frame.data) & 0x0F
            self.ext_can_data = list(frame.data[:8]) + [0] * max(0, 8 - len(frame.data))
            self.ext_can_rx_flag = True
            echo_id = unpack_pic18_sid(*self.txb1_sid)
            return CANFrame(arb_id=echo_id, data=self.ext_can_data[:self.ext_can_dlc])
        if sid == self.rxf2_sid:
            if len(frame.data) >= 2:
                self.speed_low, self.speed_high = frame.data[0], frame.data[1]
            return None
        return None


def run_sil_check() -> int:
    # 1. Verify bit packing matches Initial.inc / Use_Register.inc constants
    assert pack_pic18_sid(0x300) == (0x60, 0x00), "TXB0 0x300 mismatch"
    assert pack_pic18_sid(0x100) == (0x20, 0x00), "RXF0 0x100 mismatch"
    assert pack_pic18_sid(0x069) == (0x0D, 0x20), "RXF2 0x069 mismatch"
    assert pack_pic18_sid(0x200) == (0x40, 0x00), "RXF1 0x200 mismatch"
    assert pack_pic18_sid(0x201) == (0x40, 0x20), "TXB1 0x201 mismatch"

    sim = PIC18ECANMode0Sim(rx_ext_id=0x200, echo_tx_id=0x201)
    # 2. Existing 0x100 Gear frame still captured without spurious Echo
    assert sim.receive(CANFrame(0x100, [0x00, 0x00, 0x00, 0x02, 0, 0, 0, 0])) is None
    assert sim.gear_register == 0x02

    # 3. New 0x200 Extra CAN frame triggers immediate 0x201 Echo with identical payload
    payload = [0x11, 0x22, 0x33, 0x44, 0x55, 0x66, 0x77, 0x88]
    echo = sim.receive(CANFrame(0x200, payload))
    assert echo is not None, "Expected TXB1 Echo frame on 0x201"
    assert echo.arb_id == 0x201
    assert echo.data == payload
    assert sim.ext_can_rx_flag is True
    assert sim.ext_can_dlc == 8

    # 4. Unfiltered ID is rejected
    assert sim.receive(CANFrame(0x555, [0xAA, 0xBB])) is None

    print("[TGB-911745-SIL-PASS] SIDH/SIDL packing verified (0x200->0x201), RXF0/RXF1 isolation OK, Echo 8/8 bytes exact match.")
    return 0


def run_live_zlg(interface: str, channel: str, bitrate: int, rx_id: int, echo_id: int) -> int:
    import can  # python-can

    payload = [0xAA, 0x55, 0x12, 0x34, 0x56, 0x78, 0x9A, 0xBC]
    with can.interface.Bus(interface=interface, channel=channel, bitrate=bitrate) as bus:
        tx = can.Message(arbitration_id=rx_id, data=payload, is_extended_id=False)
        bus.send(tx)
        print(f"[ZLG-TX] ID={hex(rx_id)} DATA={[hex(b) for b in payload]}")
        reply = bus.recv(timeout=2.0)
        if reply is None:
            print("[ZLG-FAIL] Timeout waiting for Echo reply")
            return 1
        print(f"[ZLG-RX] ID={hex(reply.arbitration_id)} DATA={[hex(b) for b in reply.data]}")
        if reply.arbitration_id == echo_id and list(reply.data) == payload:
            print("[ZLG-ECHO-PASS] Hardware CAN Echo verified!")
            return 0
        print("[ZLG-ECHO-MISMATCH]")
        return 2


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--simulate", action="store_true", help="Run offline PIC18F25K80 ECAN SIL check")
    parser.add_argument("--live", action="store_true", help="Run live python-can ZLG Echo check")
    parser.add_argument("--interface", default="canalystii", help="python-can interface name")
    parser.add_argument("--channel", default="0", help="CAN channel")
    parser.add_argument("--bitrate", type=int, default=500000, help="CAN bitrate (default 500000)")
    parser.add_argument("--rx-id", type=lambda s: int(s, 0), default=0x200)
    parser.add_argument("--echo-id", type=lambda s: int(s, 0), default=0x201)
    args = parser.parse_args()
    if args.live:
        return run_live_zlg(args.interface, args.channel, args.bitrate, args.rx_id, args.echo_id)
    return run_sil_check()


if __name__ == "__main__":
    sys.exit(main())
