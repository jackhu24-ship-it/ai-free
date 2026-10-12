"""
Closure Unit Tests for VEO3 Generator (Fixed-Seven File 4/7)
Tests:
- Parameter boundary validation (Phase 1 Ingress)
- Kernel dispatch and mock status polling
- Pipeline integration & Zero-Desktop vault routing
- Phase 4 ZDR scrub and audit fingerprinting
"""

import pytest
from src.engine.kernels.veo3_generator_kernel import Veo3GeneratorKernel
from src.engine.modules.veo3_generator import Veo3Generator
from src.engine.pipeline.veo3_generator_integration import Veo3GeneratorPipelineIntegration
from src.governance.veo3_generator_zdr_audit import Veo3GeneratorZDRAudit

def test_veo3_generator_closure_ingress():
    gen = Veo3Generator()

    # Empty prompt breach
    with pytest.raises(ValueError):
        gen.generate_video(prompt="")

    # Unsupported resolution breach
    with pytest.raises(ValueError):
        gen.generate_video(prompt="Cyberpunk drone shot", resolution="8k")

    # Unsupported aspect ratio breach
    with pytest.raises(ValueError):
        gen.generate_video(prompt="Cyberpunk drone shot", aspect_ratio="4:3")

def test_veo3_generator_kernel_and_module_execution():
    gen = Veo3Generator()
    res = gen.generate_video(
        prompt="PHANToM Grid aircraft carrier sailing across neon ocean",
        model="fast",
        resolution="1080p",
        aspect_ratio="16:9",
        duration=8,
        with_audio=True
    )

    assert res["status"] == "COMPLETED"
    assert "VEO-" in res["task_id"]
    assert res["resolution"] == "1080p"
    assert res["duration_sec"] == 8
    assert res["zdr_verified"] is True
    assert "storage.googleapis.com" in res["video_url"]

def test_veo3_pipeline_integration_vault_routing():
    pipeline = Veo3GeneratorPipelineIntegration()
    result = pipeline.produce_and_route_video(
        prompt="Autonomous Drone Racing in Hong Kong Neon Alley"
    )

    assert result["zero_desktop_pollution"] is True
    assert "Videos_1080P" in result["vault_destination"]
    assert result["pipeline_status"] == "DISPATCHED_TO_VAULT"

def test_veo3_zdr_audit_scrub():
    audit = Veo3GeneratorZDRAudit()
    payload = {"task_id": "VEO-1234", "api_token": "SECRET_KEY_999", "temp_buf": "bytes"}

    residual = audit.perform_zdr_scrub(payload)
    assert residual == 0.0

    cert = audit.issue_audit_certificate("VEO-1234", residual)
    assert cert["zdr_passed"] is True
    assert len(cert["sha256"]) == 64
