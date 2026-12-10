"""
Unit Tests for PG-MOD-43-REAL-HARDWARE-HIL Physical Hardware-in-the-Loop Probe
and #![no_std] STM32H7/AURIX MCU Firmware Driver.
Strictly Pure ASCII Compliant. Line length <= 100 characters.
"""

from pathlib import Path

from src.kernels.real_hardware_hil_probe import (
    execute_physical_hil_certification,
    probe_real_can_bus,
    probe_real_nvidia_hardware,
)


def test_probe_real_nvidia_and_can_interfaces() -> None:
    gpu_res = probe_real_nvidia_hardware()
    assert gpu_res["source"] == "PHYSICAL_NVML_SMI"
    assert isinstance(gpu_res["hardware_detected"], bool)
    assert isinstance(gpu_res["devices"], list)

    can_res = probe_real_can_bus(channel="can0")
    assert can_res["channel"] == "can0"
    assert isinstance(can_res["can_connected"], bool)


def test_execute_physical_hil_certification_and_zdr(tmp_path: Path) -> None:
    evidence = execute_physical_hil_certification(tmp_path)
    assert evidence["module_id"] == "PG-MOD-43-REAL-HARDWARE-HIL"
    assert evidence["zdr_verified"] is True
    assert evidence["residual_mb"] == 0.00
    assert evidence["worm_hardware_seal"].startswith("WORM-REAL-HW-")
    assert (tmp_path / "physical_hil_evidence.json").exists()


def test_mcu_no_std_firmware_integrity() -> None:
    rs_path = Path("src/kernels/physical_board_adc_can.rs")
    assert rs_path.exists()
    content = rs_path.read_text(encoding="ascii")
    assert "#![no_std]" in content
    assert "ADC1_DR_ADDR" in content
    assert "TIM1_BDTR_ADDR" in content
    assert "hardware_adc_and_pwm_reflex_isr" in content
