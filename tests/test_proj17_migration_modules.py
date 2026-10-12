"""
Unit Tests for PROJ-17 Core Infrastructure Modules
Covers:
- LosslessMCPConfigInjector
- ZeroTouchEventBus
- AdaptiveTrimmingMemoryOS
- MCUDigitalTwinVerifier
"""

import json
import pytest
from scripts.safe_mcp_config_injector import LosslessMCPConfigInjector
from src.engine.zero_touch_event_bus import ZeroTouchEventBus
from src.guards.adaptive_memory_os import AdaptiveTrimmingMemoryOS
from src.models.mcu_digital_twin import MCUDigitalTwinVerifier

def test_lossless_mcp_config_injector():
    injector = LosslessMCPConfigInjector()
    existing_config = json.dumps({
        "mcpServers": {
            "existing_server": {
                "command": "node",
                "args": ["server.js"]
            }
        }
    })

    # Non-destructive merge
    merged = injector.merge_config(
        existing_json_str=existing_config,
        server_name="phantom_grid_hub",
        command="python",
        args=["C:\\repo\\server.py"]
    )

    servers = merged["mcpServers"]
    assert "existing_server" in servers
    assert "phantom_grid_hub" in servers
    assert servers["phantom_grid_hub"]["command"] == "python"

def test_zero_touch_event_bus():
    bus = ZeroTouchEventBus()
    received = []

    def mock_coder(evt):
        received.append(("coder", evt["payload"]))

    def faulty_handler(evt):
        raise ValueError("Handler crash simulation!")

    bus.subscribe("TASK_COMPLETED", mock_coder)
    bus.subscribe("TASK_COMPLETED", faulty_handler)

    # Publish event
    evt = bus.publish("TASK_COMPLETED", {"code": "def solve(): pass"}, sender="CoderAgent")
    assert bus.total_dispatched == 1
    assert len(received) == 1
    # Check Dead-Letter Queue (DLQ) caught the crash
    assert len(bus.dead_letter_queue) == 1
    assert "Handler crash" in bus.dead_letter_queue[0]["error"]

def test_adaptive_trimming_memory_os():
    mem = AdaptiveTrimmingMemoryOS(max_l1_lines=10, trim_ratio=0.5)

    # Append 9 lines (no trim yet)
    for i in range(9):
        mem.append_l1("EDIT_FILE", f"line {i}")
    assert len(mem.l1_hot_log) == 9
    assert len(mem.l2_knowledge_base) == 0

    # Append 10th line (triggers adaptive trimming of 5 lines into L2 Obsidian note)
    mem.append_l1("EDIT_FILE", "line 10")
    assert len(mem.l1_hot_log) == 5
    assert len(mem.l2_knowledge_base) == 1
    assert "[[Knowledge_" in mem.l2_knowledge_base[0]

    # Pin to L3
    entry = mem.pin_to_l3("STATUTE_RULE_28", "Never make the same mistake twice")
    assert "L3_STATUTE::STATUTE_RULE_28" in entry
    assert len(mem.l3_cold_catalog) == 1

def test_mcu_digital_twin_verifier():
    verifier = MCUDigitalTwinVerifier(mcu_model="PIC16F18313")

    # Safe PWM configuration
    res_safe = verifier.configure_pwm(frequency_hz=1000, duty_cycle_percent=50.0, pin_a_output=True)
    assert res_safe["safe_to_burn"] is True
    assert res_safe["actual_freq_hz"] > 0
    assert len(res_safe["violations"]) == 0

    # Unsafe PWM configuration (Pin not set to output)
    res_unsafe = verifier.configure_pwm(frequency_hz=1000, duty_cycle_percent=50.0, pin_a_output=False)
    assert res_unsafe["safe_to_burn"] is False
    assert len(res_unsafe["violations"]) > 0
    assert "未被配置為輸出" in res_unsafe["violations"][0]
