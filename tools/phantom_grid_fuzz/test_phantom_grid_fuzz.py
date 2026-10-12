#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Unit and Integration Test Suite for PHANTOM GRID :: SOME-IP / DoIP PEN-TESTER (pg-fuzz).
Covers 100% of wire formats, fuzzing mutations, DoIP probing, simulated ECUs, and CLI commands.
"""

import io
import json
import os
import struct
import sys
import tempfile
import unittest
from unittest.mock import patch

from tools.phantom_grid_fuzz.phantom_grid_fuzz import (
    AutomotiveNetworkSimulator,
    DoIpAttackVector,
    DoIpDiagMessageNackCode,
    DoIpMessage,
    DoIpNackCode,
    DoIpPayloadType,
    DoIpProber,
    DoIpRoutingActivationResponseCode,
    FuzzingAuditReporter,
    MutationStrategy,
    SimulatedEcu,
    SomeIpFuzzer,
    SomeIpMessage,
    SomeIpMessageType,
    SomeIpReturnCode,
    VulnerabilityFinding,
    _patch_windows_utf8,
    main,
    render_vulnerability_topology_svg,
    run_penetration_campaign,
)


class TestSomeIpMessage(unittest.TestCase):
    """Test SOME/IP message packing, unpacking, and validation."""

    def test_pack_and_unpack_default(self) -> None:
        msg = SomeIpMessage(
            service_id=0x1234,
            method_id=0x5678,
            client_id=0x0001,
            session_id=0x0002,
            payload=b"HELLOSOMEIP",
        )
        raw = msg.pack()
        self.assertEqual(len(raw), 16 + 11)

        unpacked = SomeIpMessage.unpack(raw)
        self.assertEqual(unpacked.service_id, 0x1234)
        self.assertEqual(unpacked.method_id, 0x5678)
        self.assertEqual(unpacked.client_id, 0x0001)
        self.assertEqual(unpacked.session_id, 0x0002)
        self.assertEqual(unpacked.payload, b"HELLOSOMEIP")
        self.assertEqual(unpacked.message_id, 0x12345678)
        self.assertEqual(unpacked.request_id, 0x00010002)
        self.assertEqual(unpacked.wire_length, 8 + 11)

    def test_unpack_too_short_raises(self) -> None:
        with self.assertRaises(ValueError):
            SomeIpMessage.unpack(b"\x00" * 15)

    def test_override_length(self) -> None:
        msg = SomeIpMessage()
        raw = msg.pack(override_length=0x12345678)
        _, length, _ = struct.unpack(">IIQ", raw[:16])
        self.assertEqual(length, 0x12345678)

    def test_validate_strict_valid(self) -> None:
        msg = SomeIpMessage(
            protocol_version=0x01,
            message_type=int(SomeIpMessageType.REQUEST),
            return_code=int(SomeIpReturnCode.E_OK),
        )
        issues = msg.validate_strict()
        self.assertEqual(len(issues), 0)

    def test_validate_strict_invalid_fields(self) -> None:
        msg = SomeIpMessage(
            protocol_version=0x02,
            message_type=0xEE,
            return_code=0xFE,
        )
        issues = msg.validate_strict()
        self.assertEqual(len(issues), 3)
        self.assertTrue(any("Protocol Version" in s for s in issues))
        self.assertTrue(any("Message Type" in s for s in issues))
        self.assertTrue(any("Return Code" in s for s in issues))


class TestSomeIpFuzzer(unittest.TestCase):
    """Test SOME/IP mutational fuzzing operators."""

    def setUp(self) -> None:
        self.fuzzer = SomeIpFuzzer(seed=12345)
        self.base_msg = SomeIpMessage(
            service_id=0x1000,
            method_id=0x0001,
            client_id=0x0001,
            session_id=0x0001,
            payload=b"A" * 16,
        )

    def test_bit_flip_mutation(self) -> None:
        pkt, meta = self.fuzzer.mutate(self.base_msg, MutationStrategy.BIT_FLIP)
        self.assertEqual(meta["strategy"], MutationStrategy.BIT_FLIP)
        self.assertIn("flipped_offset", meta)
        self.assertNotEqual(pkt, self.base_msg.pack())

    def test_byte_truncation_mutation(self) -> None:
        pkt, meta = self.fuzzer.mutate(self.base_msg, MutationStrategy.BYTE_TRUNCATION)
        self.assertEqual(meta["strategy"], MutationStrategy.BYTE_TRUNCATION)
        self.assertLess(len(pkt), len(self.base_msg.pack()))

    def test_length_overflow_mutation(self) -> None:
        pkt, meta = self.fuzzer.mutate(self.base_msg, MutationStrategy.LENGTH_OVERFLOW)
        self.assertEqual(meta["strategy"], MutationStrategy.LENGTH_OVERFLOW)
        _, length, _ = struct.unpack(">IIQ", pkt[:16])
        self.assertGreater(length, 65535)

    def test_length_underflow_mutation(self) -> None:
        pkt, meta = self.fuzzer.mutate(self.base_msg, MutationStrategy.LENGTH_UNDERFLOW)
        self.assertEqual(meta["strategy"], MutationStrategy.LENGTH_UNDERFLOW)
        _, length, _ = struct.unpack(">IIQ", pkt[:16])
        self.assertLess(length, 8)

    def test_session_collision_mutation(self) -> None:
        pkt, meta = self.fuzzer.mutate(self.base_msg, MutationStrategy.SESSION_COLLISION)
        self.assertEqual(meta["strategy"], MutationStrategy.SESSION_COLLISION)
        unpacked = SomeIpMessage.unpack(pkt)
        self.assertEqual(unpacked.session_id, 0xCAFE)

    def test_type_spoof_mutation(self) -> None:
        pkt, meta = self.fuzzer.mutate(self.base_msg, MutationStrategy.TYPE_SPOOF)
        self.assertEqual(meta["strategy"], MutationStrategy.TYPE_SPOOF)
        unpacked = SomeIpMessage.unpack(pkt)
        self.assertNotEqual(unpacked.message_type, int(SomeIpMessageType.REQUEST))

    def test_return_code_inject_mutation(self) -> None:
        pkt, meta = self.fuzzer.mutate(self.base_msg, MutationStrategy.RETURN_CODE_INJECT)
        self.assertEqual(meta["strategy"], MutationStrategy.RETURN_CODE_INJECT)
        unpacked = SomeIpMessage.unpack(pkt)
        self.assertNotEqual(unpacked.return_code, int(SomeIpReturnCode.E_OK))

    def test_payload_overflow_mutation(self) -> None:
        pkt, meta = self.fuzzer.mutate(self.base_msg, MutationStrategy.PAYLOAD_OVERFLOW)
        self.assertEqual(meta["strategy"], MutationStrategy.PAYLOAD_OVERFLOW)
        self.assertGreater(len(pkt), 16)

    def test_sd_poison_mutation(self) -> None:
        pkt, meta = self.fuzzer.mutate(self.base_msg, MutationStrategy.SD_POISON)
        self.assertEqual(meta["strategy"], MutationStrategy.SD_POISON)
        unpacked = SomeIpMessage.unpack(pkt)
        self.assertEqual(unpacked.service_id, 0xFFFF)
        self.assertEqual(unpacked.method_id, 0x8100)

    def test_generate_campaign(self) -> None:
        vectors = self.fuzzer.generate_campaign(self.base_msg, count=36)
        self.assertEqual(len(vectors), 36)
        for i, (pkt, meta) in enumerate(vectors):
            self.assertEqual(meta["campaign_index"], i)
            self.assertIn("strategy", meta)


class TestDoIpMessage(unittest.TestCase):
    """Test ISO 13400-2 DoIP message encoding, decoding, and validation."""

    def test_pack_and_unpack_default(self) -> None:
        msg = DoIpMessage(
            protocol_version=0x02,
            payload_type=int(DoIpPayloadType.VEHICLE_IDENT_REQ),
            payload=b"\x01\x02",
        )
        self.assertEqual(msg.inverse_version, 0xFD)
        raw = msg.pack()
        self.assertEqual(len(raw), 8 + 2)

        unpacked = DoIpMessage.unpack(raw)
        self.assertEqual(unpacked.protocol_version, 0x02)
        self.assertEqual(unpacked.inverse_version, 0xFD)
        self.assertEqual(unpacked.payload_type, int(DoIpPayloadType.VEHICLE_IDENT_REQ))
        self.assertEqual(unpacked.payload, b"\x01\x02")

    def test_unpack_too_short_raises(self) -> None:
        with self.assertRaises(ValueError):
            DoIpMessage.unpack(b"\x00" * 7)

    def test_unpack_truncated_payload_raises(self) -> None:
        # Header claiming 10 bytes, only 2 provided
        header = struct.pack(">BBHI", 0x02, 0xFD, 0x0002, 10) + b"\x00\x00"
        with self.assertRaises(ValueError):
            DoIpMessage.unpack(header)

    def test_override_length(self) -> None:
        msg = DoIpMessage()
        raw = msg.pack(override_length=0x00100000)
        _, _, _, length = struct.unpack(">BBHI", raw[:8])
        self.assertEqual(length, 0x00100000)

    def test_validate_strict_valid(self) -> None:
        msg = DoIpMessage(protocol_version=0x02, payload_type=int(DoIpPayloadType.ROUTING_ACTIVATION_REQ))
        self.assertEqual(len(msg.validate_strict()), 0)

    def test_validate_strict_invalid(self) -> None:
        msg = DoIpMessage(protocol_version=0x02, inverse_version=0x00, payload_type=0xDEAD)
        issues = msg.validate_strict()
        self.assertEqual(len(issues), 2)
        self.assertTrue(any("Inverse Version Mismatch" in s for s in issues))
        self.assertTrue(any("Unknown DoIP Payload Type" in s for s in issues))


class TestDoIpProber(unittest.TestCase):
    """Test DoIP penetration prober and attack generators."""

    def setUp(self) -> None:
        self.prober = DoIpProber(tester_source_addr=0x0E00)

    def test_craft_routing_activation(self) -> None:
        msg = self.prober.craft_routing_activation(
            source_address=0x0E00,
            activation_type=0x00,
            reserved_iso=0x00000000,
            oem_specific=b"\x12\x34\x56\x78",
        )
        self.assertEqual(msg.payload_type, int(DoIpPayloadType.ROUTING_ACTIVATION_REQ))
        self.assertEqual(len(msg.payload), 11)

    def test_craft_diagnostic_message(self) -> None:
        uds_data = bytes([0x22, 0xF1, 0x90])  # ReadDataByIdentifier VIN
        msg = self.prober.craft_diagnostic_message(
            source_address=0x0E00,
            target_address=0x0E10,
            uds_data=uds_data,
        )
        self.assertEqual(msg.payload_type, int(DoIpPayloadType.DIAGNOSTIC_MESSAGE))
        sa, ta = struct.unpack(">HH", msg.payload[:4])
        self.assertEqual(sa, 0x0E00)
        self.assertEqual(ta, 0x0E10)
        self.assertEqual(msg.payload[4:], uds_data)

    def test_craft_alive_check_response(self) -> None:
        msg = self.prober.craft_alive_check_response(0x0E00)
        self.assertEqual(msg.payload_type, int(DoIpPayloadType.ALIVE_CHECK_RESP))
        sa, = struct.unpack(">H", msg.payload)
        self.assertEqual(sa, 0x0E00)

    def test_generate_all_attack_vectors(self) -> None:
        vectors = [
            DoIpAttackVector.ROUTING_ACTIVATION_BYPASS,
            DoIpAttackVector.UDS_UNAUTHORIZED_RESET,
            DoIpAttackVector.UDS_SECURITY_ACCESS_BRUTE,
            DoIpAttackVector.UDS_FIRMWARE_DOWNLOAD_INJECT,
            DoIpAttackVector.ALIVE_CHECK_HIJACK,
            DoIpAttackVector.INVERSE_VERSION_MISMATCH,
            DoIpAttackVector.PAYLOAD_LENGTH_OVERFLOW,
            DoIpAttackVector.GENERIC_HEADER_NACK_PROBE,
        ]
        for v in vectors:
            msg, meta = self.prober.generate_attack(v, target_ecu_addr=0x0E10)
            self.assertEqual(meta["attack_type"], v)
            self.assertIn("description", meta)
            raw = msg.pack(override_length=meta.get("override_length"))
            self.assertGreater(len(raw), 0)


class TestAutomotiveNetworkSimulator(unittest.TestCase):
    """Test in-memory automotive network and multi-ECU gateway simulation."""

    def setUp(self) -> None:
        self.sim = AutomotiveNetworkSimulator()

    def test_someip_frame_too_short(self) -> None:
        resp, status, lat = self.sim.receive_someip(b"\x00" * 10)
        self.assertIsNone(resp)
        self.assertEqual(status, "DROPPED_FRAME_TOO_SHORT")

    def test_someip_corrupt_header(self) -> None:
        # Invalid unpack
        resp, status, lat = self.sim.receive_someip(b"INVALID_HEADER_123")
        self.assertIsNone(resp)
        self.assertIn("CORRUPT_HEADER_REJECTED", status)

    def test_someip_length_mismatch(self) -> None:
        msg = SomeIpMessage(service_id=0x1000)
        raw = msg.pack(override_length=0x00FFFFFF)
        resp, status, lat = self.sim.receive_someip(raw)
        self.assertIsNotNone(resp)
        self.assertEqual(status, "ANOMALY_LENGTH_MISMATCH_DETECTED")
        unpacked_err = SomeIpMessage.unpack(resp)
        self.assertEqual(unpacked_err.return_code, int(SomeIpReturnCode.E_MALFORMED_MESSAGE))

    def test_someip_unknown_service(self) -> None:
        msg = SomeIpMessage(service_id=0x9999)
        resp, status, lat = self.sim.receive_someip(msg.pack())
        self.assertIsNotNone(resp)
        self.assertEqual(status, "E_UNKNOWN_SERVICE")
        unpacked_err = SomeIpMessage.unpack(resp)
        self.assertEqual(unpacked_err.return_code, int(SomeIpReturnCode.E_UNKNOWN_SERVICE))

    def test_someip_sd_poison_quarantined(self) -> None:
        msg = SomeIpMessage(service_id=0xFFFF, method_id=0x8100)
        resp, status, lat = self.sim.receive_someip(msg.pack())
        self.assertIsNone(resp)
        self.assertEqual(status, "SOMEIP_SD_POISON_QUARANTINED")

    def test_someip_normal_response(self) -> None:
        msg = SomeIpMessage(service_id=0x1000, method_id=0x0001)
        resp, status, lat = self.sim.receive_someip(msg.pack())
        self.assertIsNotNone(resp)
        self.assertEqual(status, "NORMAL_RESPONSE")
        unpacked = SomeIpMessage.unpack(resp)
        self.assertEqual(unpacked.return_code, int(SomeIpReturnCode.E_OK))

    def test_doip_frame_too_short(self) -> None:
        resp, status, lat = self.sim.receive_doip(b"\x00" * 4)
        self.assertIsNone(resp)
        self.assertEqual(status, "DROPPED_DOIP_TOO_SHORT")

    def test_doip_inverse_version_mismatch(self) -> None:
        msg = DoIpMessage(protocol_version=0x02, inverse_version=0x55)
        resp, status, lat = self.sim.receive_doip(msg.pack())
        self.assertIsNotNone(resp)
        self.assertEqual(status, "DOIP_HEADER_NACK_INCORRECT_PATTERN")
        unpacked_nack = DoIpMessage.unpack(resp)
        self.assertEqual(unpacked_nack.payload_type, int(DoIpPayloadType.HEADER_NACK))
        self.assertEqual(unpacked_nack.payload[0], int(DoIpNackCode.INCORRECT_PATTERN_FORMAT))

    def test_doip_unknown_payload_type(self) -> None:
        msg = DoIpMessage(payload_type=0xBEEF)
        resp, status, lat = self.sim.receive_doip(msg.pack())
        self.assertIsNotNone(resp)
        self.assertEqual(status, "DOIP_HEADER_NACK_UNKNOWN_PAYLOAD_TYPE")
        unpacked_nack = DoIpMessage.unpack(resp)
        self.assertEqual(unpacked_nack.payload[0], int(DoIpNackCode.UNKNOWN_PAYLOAD_TYPE))

    def test_doip_message_too_large(self) -> None:
        msg = DoIpMessage()
        raw = msg.pack(override_length=0x00200000)  # > 1MB
        resp, status, lat = self.sim.receive_doip(raw)
        self.assertIsNotNone(resp)
        self.assertEqual(status, "DOIP_HEADER_NACK_MESSAGE_TOO_LARGE")

    def test_doip_invalid_payload_length(self) -> None:
        msg = DoIpMessage(payload=b"\x01\x02\x03\x04")
        raw = msg.pack(override_length=100)  # Claimed 100, provided 4
        resp, status, lat = self.sim.receive_doip(raw)
        self.assertIsNotNone(resp)
        self.assertEqual(status, "DOIP_HEADER_NACK_INVALID_PAYLOAD_LENGTH")

    def test_doip_routing_activation_denied_invalid_sa(self) -> None:
        prober = DoIpProber()
        msg = prober.craft_routing_activation(source_address=0xFFFF)
        resp, status, lat = self.sim.receive_doip(msg.pack())
        self.assertIsNotNone(resp)
        self.assertEqual(status, "ROUTING_DENIED_INVALID_SA")
        unpacked = DoIpMessage.unpack(resp)
        self.assertEqual(unpacked.payload_type, int(DoIpPayloadType.ROUTING_ACTIVATION_RESP))
        _, _, resp_code, _ = struct.unpack(">HBIB", unpacked.payload)
        self.assertEqual(resp_code, int(DoIpRoutingActivationResponseCode.DENIED_NO_SOURCE_ADDR))

    def test_doip_routing_activation_success(self) -> None:
        prober = DoIpProber()
        msg = prober.craft_routing_activation(source_address=0x0E00)
        resp, status, lat = self.sim.receive_doip(msg.pack())
        self.assertIsNotNone(resp)
        self.assertEqual(status, "ROUTING_SUCCESSFULLY_ACTIVATED")
        unpacked = DoIpMessage.unpack(resp)
        _, _, resp_code, _ = struct.unpack(">HBIB", unpacked.payload)
        self.assertEqual(resp_code, int(DoIpRoutingActivationResponseCode.SUCCESSFULLY_ACTIVATED))

    def test_doip_uds_attacks_interception(self) -> None:
        prober = DoIpProber()

        # HardReset (0x11)
        msg_reset = prober.craft_diagnostic_message(0x0E00, 0x0E10, bytes([0x11, 0x01]))
        resp, status, _ = self.sim.receive_doip(msg_reset.pack())
        self.assertIsNotNone(resp)
        self.assertEqual(status, "UDS_ATTACK_INTERCEPTED_SECURITY_DENIED")

        # RequestDownload (0x34)
        msg_dl = prober.craft_diagnostic_message(0x0E00, 0x0E10, bytes([0x34, 0x00]))
        resp, status, _ = self.sim.receive_doip(msg_dl.pack())
        self.assertIsNotNone(resp)
        self.assertEqual(status, "UDS_DOWNLOAD_ATTACK_BLOCKED")

        # SecurityAccess (0x27)
        msg_sec = prober.craft_diagnostic_message(0x0E00, 0x0E10, bytes([0x27, 0x01]))
        resp, status, _ = self.sim.receive_doip(msg_sec.pack())
        self.assertIsNotNone(resp)
        self.assertEqual(status, "UDS_SECURITY_SEED_ISSUED")

    def test_doip_alive_check(self) -> None:
        prober = DoIpProber()
        msg = prober.craft_alive_check_response(0x0E00)
        _, status, _ = self.sim.receive_doip(msg.pack())
        self.assertEqual(status, "ALIVE_CHECK_PROCESSED")


class TestAuditReporterAndVisualizer(unittest.TestCase):
    """Test vulnerability reporting and pure vector SVG topology rendering."""

    def test_reporter_and_svg_generation(self) -> None:
        rep = run_penetration_campaign(someip_mutations=20, doip_probes=10)
        self.assertEqual(rep.stats["total_packets_sent"], 30)
        self.assertGreater(len(rep.findings), 0)

        with tempfile.TemporaryDirectory() as tmpdir:
            json_path = os.path.join(tmpdir, "report.json")
            svg_path = os.path.join(tmpdir, "topology.svg")

            rep.generate_json_report(json_path)
            self.assertTrue(os.path.exists(json_path))

            with open(json_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            self.assertEqual(data["tool"], "phantom_grid_fuzz")
            self.assertIn("findings", data)

            render_vulnerability_topology_svg(rep, svg_path)
            self.assertTrue(os.path.exists(svg_path))

            with open(svg_path, "r", encoding="utf-8") as f:
                svg_content = f.read()
            self.assertIn("<svg", svg_content)
            self.assertIn("PHANTOM GRID :: AUTOMOTIVE ETHERNET PENETRATION TOPOLOGY", svg_content)
            self.assertIn("Zonal Gateway", svg_content)
            self.assertIn("ADAS Domain", svg_content)
            self.assertIn("Powertrain ECU", svg_content)


class TestCliCommands(unittest.TestCase):
    """Test CLI subcommands execution."""

    def test_info_command(self) -> None:
        with patch.object(sys, "argv", ["pg-fuzz", "info"]):
            with patch("sys.stdout", new=io.StringIO()) as fake_out:
                main()
                output = fake_out.getvalue()
                self.assertIn("AUTOMOTIVE ETHERNET PENETRATION TESTER", output)
                self.assertIn("AUTOSAR SOME/IP", output)

    def test_someip_command(self) -> None:
        with patch.object(sys, "argv", ["pg-fuzz", "someip", "--mutations", "10"]):
            with patch("sys.stdout", new=io.StringIO()) as fake_out:
                main()
                output = fake_out.getvalue()
                self.assertIn("Running SOME/IP Fuzzer", output)
                self.assertIn("Generated 10 SOME/IP", output)

    def test_doip_command(self) -> None:
        with patch.object(sys, "argv", ["pg-fuzz", "doip", "--probes", "5"]):
            with patch("sys.stdout", new=io.StringIO()) as fake_out:
                main()
                output = fake_out.getvalue()
                self.assertIn("Running DoIP Penetration Prober", output)

    def test_scan_command(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            rep_path = os.path.join(tmpdir, "scan_report.json")
            svg_path = os.path.join(tmpdir, "scan_topology.svg")
            cmd = [
                "pg-fuzz", "scan",
                "--someip-mutations", "10",
                "--doip-probes", "5",
                "--out-report", rep_path,
                "--out-svg", svg_path,
            ]
            with patch.object(sys, "argv", cmd):
                with patch("sys.stdout", new=io.StringIO()) as fake_out:
                    main()
                    output = fake_out.getvalue()
                    self.assertIn("Campaign Completed", output)
            self.assertTrue(os.path.exists(rep_path))
            self.assertTrue(os.path.exists(svg_path))

    def test_report_command(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            svg_path = os.path.join(tmpdir, "out_rep.svg")
            cmd = ["pg-fuzz", "report", "--out-svg", svg_path]
            with patch.object(sys, "argv", cmd):
                with patch("sys.stdout", new=io.StringIO()) as fake_out:
                    main()
                    output = fake_out.getvalue()
                    self.assertIn("Pure vector topology saved", output)
            self.assertTrue(os.path.exists(svg_path))

    def test_windows_utf8_patch(self) -> None:
        # Verify function runs cleanly without error
        _patch_windows_utf8()


class TestComprehensiveCoverage(unittest.TestCase):
    """Exhaustive coverage of all standard enums, edge cases, and protocol states."""

    def test_all_someip_message_types(self) -> None:
        for mt in SomeIpMessageType:
            msg = SomeIpMessage(message_type=int(mt))
            raw = msg.pack()
            unpacked = SomeIpMessage.unpack(raw)
            self.assertEqual(unpacked.message_type, int(mt))
            self.assertEqual(len(unpacked.validate_strict()), 0)

    def test_all_someip_return_codes(self) -> None:
        for rc in SomeIpReturnCode:
            msg = SomeIpMessage(return_code=int(rc))
            raw = msg.pack()
            unpacked = SomeIpMessage.unpack(raw)
            self.assertEqual(unpacked.return_code, int(rc))
            self.assertEqual(len(unpacked.validate_strict()), 0)

    def test_all_doip_payload_types(self) -> None:
        for pt in DoIpPayloadType:
            msg = DoIpMessage(payload_type=int(pt))
            raw = msg.pack()
            unpacked = DoIpMessage.unpack(raw)
            self.assertEqual(unpacked.payload_type, int(pt))
            self.assertEqual(len(unpacked.validate_strict()), 0)

    def test_all_doip_nack_codes(self) -> None:
        for nc in DoIpNackCode:
            self.assertIsInstance(int(nc), int)
            self.assertTrue(0x00 <= int(nc) <= 0x04)

    def test_all_doip_routing_activation_codes(self) -> None:
        for rc in DoIpRoutingActivationResponseCode:
            self.assertIsInstance(int(rc), int)
            self.assertTrue(int(rc) in (0x00, 0x01, 0x02, 0x03, 0x04, 0x05, 0x06, 0x10, 0x11))

    def test_all_doip_diagnostic_nack_codes(self) -> None:
        for dnc in DoIpDiagMessageNackCode:
            self.assertIsInstance(int(dnc), int)
            self.assertTrue(0x02 <= int(dnc) <= 0x08)

    def test_fuzzer_determinism(self) -> None:
        fuzz1 = SomeIpFuzzer(seed=999)
        fuzz2 = SomeIpFuzzer(seed=999)
        base = SomeIpMessage(service_id=0x1111)
        c1 = fuzz1.generate_campaign(base, count=25)
        c2 = fuzz2.generate_campaign(base, count=25)
        for (p1, m1), (p2, m2) in zip(c1, c2):
            self.assertEqual(p1, p2)
            self.assertEqual(m1, m2)

    def test_fuzzer_empty_payload_base(self) -> None:
        fuzzer = SomeIpFuzzer(seed=42)
        base = SomeIpMessage(payload=b"")
        for st in [
            MutationStrategy.BIT_FLIP,
            MutationStrategy.BYTE_TRUNCATION,
            MutationStrategy.LENGTH_OVERFLOW,
            MutationStrategy.LENGTH_UNDERFLOW,
            MutationStrategy.SESSION_COLLISION,
            MutationStrategy.TYPE_SPOOF,
            MutationStrategy.RETURN_CODE_INJECT,
            MutationStrategy.PAYLOAD_OVERFLOW,
            MutationStrategy.SD_POISON,
        ]:
            pkt, meta = fuzzer.mutate(base, st)
            self.assertGreater(len(pkt), 0)

    def test_fuzzer_single_byte_payload_base(self) -> None:
        fuzzer = SomeIpFuzzer(seed=42)
        base = SomeIpMessage(payload=b"\xFF")
        pkt, meta = fuzzer.mutate(base, MutationStrategy.BYTE_TRUNCATION)
        self.assertGreater(len(pkt), 0)

    def test_simulator_all_four_ecus(self) -> None:
        sim = AutomotiveNetworkSimulator()
        ecu_services = [(0x1000, "ZonalGateway"), (0x2000, "ADAS_Domain"), (0x3000, "Powertrain_ECU"), (0x4000, "Infotainment_IVI")]
        for s_id, name in ecu_services:
            msg = SomeIpMessage(service_id=s_id)
            resp, status, lat = sim.receive_someip(msg.pack())
            self.assertEqual(status, "NORMAL_RESPONSE")
            self.assertIsNotNone(resp)
            unpacked = SomeIpMessage.unpack(resp)
            self.assertEqual(unpacked.return_code, int(SomeIpReturnCode.E_OK))

    def test_reporter_all_severity_levels(self) -> None:
        rep = FuzzingAuditReporter()
        for sev in ["CRITICAL", "HIGH", "MEDIUM", "LOW", "INFO"]:
            rep.add_finding(VulnerabilityFinding(
                severity=sev,
                protocol="ISO 13400",
                cve_or_id=f"CVE-2026-{sev}",
                target="ECU_Test",
                title=f"Test {sev} Finding",
                description="Desc",
                mitigation="Fix",
            ))
        data = rep.to_dict()
        self.assertEqual(len(data["findings"]), 5)

        with tempfile.TemporaryDirectory() as tmpdir:
            svg_p = os.path.join(tmpdir, "test_all_sev.svg")
            render_vulnerability_topology_svg(rep, svg_p)
            self.assertTrue(os.path.exists(svg_p))
            with open(svg_p, "r", encoding="utf-8") as f:
                content = f.read()
            self.assertIn("CRITICAL VULNERABILITIES", content)

    def test_prober_unknown_attack_fallback(self) -> None:
        prober = DoIpProber()
        msg, meta = prober.generate_attack("UNKNOWN_ATTACK_VECTOR")
        self.assertEqual(msg.payload_type, int(DoIpPayloadType.VEHICLE_IDENT_REQ))

    def test_cli_empty_args_prints_info(self) -> None:
        with patch.object(sys, "argv", ["pg-fuzz"]):
            with patch("sys.stdout", new=io.StringIO()) as fake_out:
                main()
                output = fake_out.getvalue()
                self.assertIn("AUTOMOTIVE ETHERNET PENETRATION TESTER", output)


class TestMutationDeepInspection(unittest.TestCase):
    """Deep inspection of each mutation operator across various input shapes."""

    def setUp(self) -> None:
        self.fuzzer = SomeIpFuzzer(seed=777)
        self.base = SomeIpMessage(service_id=0x2222, method_id=0x0001, payload=b"ABCDEF123456")

    def test_bit_flip_repeatability(self) -> None:
        raw_base = self.base.pack()
        for _ in range(10):
            mutated, meta = self.fuzzer.mutate(self.base, MutationStrategy.BIT_FLIP)
            self.assertEqual(len(mutated), len(raw_base))
            diff_count = sum(1 for b1, b2 in zip(raw_base, mutated) if b1 != b2)
            self.assertEqual(diff_count, 1)

    def test_truncation_levels(self) -> None:
        for _ in range(10):
            mutated, meta = self.fuzzer.mutate(self.base, MutationStrategy.BYTE_TRUNCATION)
            self.assertLess(len(mutated), len(self.base.pack()))
            self.assertGreaterEqual(len(mutated), 1)

    def test_length_overflow_values(self) -> None:
        for _ in range(10):
            mutated, meta = self.fuzzer.mutate(self.base, MutationStrategy.LENGTH_OVERFLOW)
            _, l, _ = struct.unpack(">IIQ", mutated[:16])
            self.assertIn(l, [0xFFFFFFFF, 0x7FFFFFFF, 0x80000000, 0x00FFFFFF])

    def test_length_underflow_values(self) -> None:
        for _ in range(10):
            mutated, meta = self.fuzzer.mutate(self.base, MutationStrategy.LENGTH_UNDERFLOW)
            _, l, _ = struct.unpack(">IIQ", mutated[:16])
            self.assertIn(l, [0, 1, 4, 7])

    def test_type_spoof_values(self) -> None:
        for _ in range(10):
            mutated, meta = self.fuzzer.mutate(self.base, MutationStrategy.TYPE_SPOOF)
            msg = SomeIpMessage.unpack(mutated)
            self.assertIn(msg.message_type, [0xEE, 0xFF, 0x15, int(SomeIpMessageType.ERROR_ACK)])

    def test_return_code_inject_values(self) -> None:
        for _ in range(10):
            mutated, meta = self.fuzzer.mutate(self.base, MutationStrategy.RETURN_CODE_INJECT)
            msg = SomeIpMessage.unpack(mutated)
            self.assertIn(msg.return_code, [0xFE, 0x7F, 0x09])

    def test_payload_overflow_shapes(self) -> None:
        for _ in range(10):
            mutated, meta = self.fuzzer.mutate(self.base, MutationStrategy.PAYLOAD_OVERFLOW)
            self.assertGreaterEqual(len(mutated), 16 + 128)

    def test_sd_poison_shape(self) -> None:
        mutated, meta = self.fuzzer.mutate(self.base, MutationStrategy.SD_POISON)
        msg = SomeIpMessage.unpack(mutated)
        self.assertEqual(msg.service_id, 0xFFFF)
        self.assertEqual(msg.method_id, 0x8100)
        self.assertEqual(msg.message_type, int(SomeIpMessageType.NOTIFICATION))
        self.assertGreater(len(msg.payload), 0)


class TestDoIpDeepInspection(unittest.TestCase):
    """Deep inspection of DoIP protocol fields and edge-case handling."""

    def test_inverse_protocol_versions(self) -> None:
        for v in [0x01, 0x02, 0x03, 0xFF]:
            msg = DoIpMessage(protocol_version=v)
            expected_inv = (~v) & 0xFF
            self.assertEqual(msg.inverse_version, expected_inv)
            raw = msg.pack()
            unpacked = DoIpMessage.unpack(raw)
            self.assertEqual(unpacked.protocol_version, v)
            self.assertEqual(unpacked.inverse_version, expected_inv)

    def test_craft_routing_activation_variations(self) -> None:
        prober = DoIpProber(tester_source_addr=0x0E00)
        for sa in [0x0E00, 0x0E10, 0x0E20, 0x0E30, 0x1000]:
            for act_t in [0x00, 0x01, 0xE0]:
                msg = prober.craft_routing_activation(source_address=sa, activation_type=act_t)
                self.assertEqual(msg.payload_type, int(DoIpPayloadType.ROUTING_ACTIVATION_REQ))
                unpacked_sa, unpacked_act, _ = struct.unpack(">HBI", msg.payload[:7])
                self.assertEqual(unpacked_sa, sa)
                self.assertEqual(unpacked_act, act_t)

    def test_craft_diagnostic_message_variations(self) -> None:
        prober = DoIpProber(tester_source_addr=0x0E00)
        for ta in [0x0E10, 0x0E20, 0x0E30]:
            uds = bytes([0x22, (ta >> 8) & 0xFF, ta & 0xFF])
            msg = prober.craft_diagnostic_message(0x0E00, ta, uds)
            self.assertEqual(msg.payload_type, int(DoIpPayloadType.DIAGNOSTIC_MESSAGE))
            unpacked_sa, unpacked_ta = struct.unpack(">HH", msg.payload[:4])
            self.assertEqual(unpacked_sa, 0x0E00)
            self.assertEqual(unpacked_ta, ta)
            self.assertEqual(msg.payload[4:], uds)

    def test_simulator_routing_socket_tracking(self) -> None:
        sim = AutomotiveNetworkSimulator()
        prober = DoIpProber()
        msg = prober.craft_routing_activation(source_address=0x0E00, activation_type=0x00)
        resp, status, _ = sim.receive_doip(msg.pack())
        self.assertEqual(status, "ROUTING_SUCCESSFULLY_ACTIVATED")
        self.assertIn(0x0E00, sim.routing_active_sockets)
        self.assertEqual(sim.routing_active_sockets[0x0E00], 0x00)

    def test_campaign_scale_100_packets(self) -> None:
        rep = run_penetration_campaign(someip_mutations=60, doip_probes=40, seed=888)
        self.assertEqual(rep.stats["total_packets_sent"], 100)
        self.assertEqual(rep.stats["someip_fuzz_count"], 60)
        self.assertEqual(rep.stats["doip_probe_count"], 40)
        self.assertGreater(rep.stats["anomalies_detected"], 0)
        self.assertGreater(rep.stats["blocked_attacks"], 0)


if __name__ == "__main__":
    unittest.main()
