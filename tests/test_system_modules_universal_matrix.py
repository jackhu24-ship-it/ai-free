"""
Tests for Closure Matrix of the 5 Core Autonomous Modules
Covers:
- AlbumAnchorParser (Shape contract & ZDR bitwise purge)
- ReverseVideoAnalyzer (Autonomous trajectory extraction to JSON, YAML, PY)
- GaussianPartitionBiasEngine (Spatial bias negative convergence)
- DirectorAgent (Waypoint kinematics smoothing)
- MultisigGate (2-of-2 Dual Signature Enclave)
"""

import hashlib
import hmac
import json

import pytest

from src.engine.kernels.gaussian_partition_kernel import GaussianPartitionBiasEngineCore
from src.engine.modules.album_anchor_parser import AlbumAnchorParserCore
from src.engine.modules.director_agent import DirectorAgentCore
from src.engine.modules.reverse_analyzer import ReverseVideoAnalyzerCore
from src.gateway.schemas.multisig_gate import MultisigGate


def test_album_anchor_parser_core():
    """Validates 4-plate album structure and ZDR bitwise destruction."""
    parser = AlbumAnchorParserCore(in_channels=3, latent_dim=16)

    plates = [
        {"type": "character", "data": "hero"},
        {"type": "depth", "data": "city"},
        {"type": "keyframe", "data": "scene"},
        {"type": "hdri", "data": "sunlight"},
    ]
    assert parser.validate_album_plates(plates) is True

    # Bad count should raise
    with pytest.raises(ValueError):
        parser.validate_album_plates(plates[:3])

    latent_shape = parser.parse_mock_latent_shape(batch_size=1)
    assert latent_shape == (1, 16, 4, 64, 64)

    # ZDR Bitwise purge
    parser.destroy()
    assert parser.destroyed is True


def test_reverse_video_analyzer_core():
    """Validates extraction of JSON, YAML, and PY scripts from video sequence."""
    analyzer = ReverseVideoAnalyzerCore()
    artifacts = analyzer.extract_trajectory_artifacts(frame_count=10)

    assert "json" in artifacts
    assert "yaml" in artifacts
    assert "py" in artifacts

    data = json.loads(artifacts["json"])
    assert len(data["trajectory"]) == 10
    assert "pos" in data["trajectory"][0]
    assert "quat" in data["trajectory"][0]
    assert data["trajectory"][0]["quat"] == [1.0, 0.0, 0.0, 0.0]


def test_gaussian_partition_bias_engine_core():
    """Validates negative convergence of Gaussian spatial bias matrix."""
    engine = GaussianPartitionBiasEngineCore(sigma=1.0)
    coords = [[0.0, 0.0, 0.0], [1.0, 1.0, 1.0]]
    centers = [[0.0, 0.0, 0.0], [2.0, 2.0, 2.0], [5.0, 5.0, 5.0]]

    bias_matrix = engine.compute_bias(coords, centers)
    assert len(bias_matrix) == 2
    assert len(bias_matrix[0]) == 3

    # All Gaussian distance decay bias must be <= 0.0
    for row in bias_matrix:
        for val in row:
            assert val <= 0.0

    # Center at same point must have bias 0.0 (-0.0)
    assert abs(bias_matrix[0][0]) < 1e-6


def test_director_agent_core():
    """Validates waypoint kinematics smoothing."""
    agent = DirectorAgentCore(max_velocity=2.0)
    waypoints = [
        {"timestamp": 0.0, "pos": [0.0, 0.0, 0.0], "quat": [1.0, 0.0, 0.0, 0.0]},
        {"timestamp": 1.0, "pos": [0.0, 0.0, 5.0], "quat": [1.0, 0.0, 0.0, 0.0]},
    ]
    smooth_pos, smooth_quat = agent.smooth_trajectory(waypoints, target_frames=120)
    assert len(smooth_pos) == 120
    assert len(smooth_quat) == 120
    assert smooth_pos[0] == [0.0, 0.0, 0.0]
    assert smooth_pos[-1] == [0.0, 0.0, 5.0]

    # Non-monotonic timestamp must fail
    bad_waypoints = [
        {"timestamp": 1.0, "pos": [0.0, 0.0, 0.0]},
        {"timestamp": 0.5, "pos": [0.0, 0.0, 1.0]},
    ]
    with pytest.raises(ValueError):
        agent.smooth_trajectory(bad_waypoints, target_frames=10)


def test_multisig_gate_fallback_hmac():
    """Validates 2-of-2 dual approval gate with cryptographic HMAC-SHA256."""
    key1_hex = "a" * 64
    key2_hex = "b" * 64
    gate = MultisigGate(key1_hex, key2_hex)

    message = b"PHANTOM_GRID_DISPATCH_ORDER_4D"
    sig1 = hmac.new(bytes.fromhex(key1_hex), message, hashlib.sha256).digest().hex()
    sig2 = hmac.new(bytes.fromhex(key2_hex), message, hashlib.sha256).digest().hex()

    assert gate.verify_request(message, sig1, sig2) is True

    # Bad signature should raise PermissionError
    bad_sig2 = hmac.new(bytes.fromhex("c" * 64), message, hashlib.sha256).digest().hex()
    with pytest.raises(PermissionError):
        gate.verify_request(message, sig1, bad_sig2)
