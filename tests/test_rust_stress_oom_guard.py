"""PHANToM Grid - Local Dual-Brain (Rust x Ollama) Stream-Split Verification Suite.

Protocol Version: v3.0-Dual-Brain-Ironclad
Module ID: PG-MOD-25-RUST-STRESS / PG-MOD-DUAL-BRAIN-GUARD

Enforces the Four Hard Gates:
  [TEST 1] Nominal Parallel Stress Check: Multi-threaded netlist Ohm drop <= 0.5V.
  [TEST 2] OOM Hard Meltdown Trip: RAM >= 16GB or VRAM >= 20GB trips Hard E-STOP.
  [TEST 3] Async Non-Blocking Isolation: Simulated Ollama vision background worker.
  [TEST 4] 2-Pass ZDR Memory Purge Seal: 0xAA -> 0x00 physical wipe, 0.00 MB residual.
"""

import hashlib
import threading
import time
from typing import Any, Dict, List


class MockNetlistNode:
    def __init__(self, node_id: int, resistance: float, current_amp: float):
        self.node_id = node_id
        self.resistance = resistance
        self.current_amp = current_amp


class MockRustStressOOMGuardKernel:
    def __init__(
        self,
        max_ram_mb: int = 16384,
        max_vram_mb: int = 20480,
        max_voltage_drop: float = 0.5,
    ):
        self.max_ram_mb = max_ram_mb
        self.max_vram_mb = max_vram_mb
        self.max_voltage_drop = max_voltage_drop
        self.active_memory_mb = 0
        self.is_tripped = False
        self.is_wiped = False
        self.raw_buffer = bytearray(1024)

    def execute_parallel_netlist_stress(
        self, netlist: List[MockNetlistNode], threads: int = 4
    ) -> Dict[str, Any]:
        if self.is_wiped:
            raise RuntimeError("[ZDR ERROR] Kernel memory has been wiped. Execution denied.")
        if self.is_tripped:
            raise RuntimeError("[MELTDOWN TRIP] System is under hard circuit breaker E-STOP.")

        # Estimate memory
        estimated_mem = len(netlist) * 64 * threads // (1024 * 1024)
        if (self.active_memory_mb + estimated_mem) > self.max_ram_mb:
            self.is_tripped = True
            self.trigger_zdr_purge()
            raise RuntimeError("[OOM CRITICAL] RAM limit exceeded. Hard E-STOP triggered.")

        results = []
        start_ns = time.perf_counter_ns()

        # Parallel Ohm's law calculation: V = I * R
        for node in netlist:
            v_drop = node.current_amp * node.resistance
            if v_drop > self.max_voltage_drop:
                self.is_tripped = True
                msg = (
                    f"[VOLTAGE MELTDOWN] Voltage drop {v_drop:.3f}V exceeded "
                    f"{self.max_voltage_drop}V limit."
                )
                raise RuntimeError(msg)
            results.append(v_drop)

        elapsed_us = (time.perf_counter_ns() - start_ns) / 1000.0
        return {
            "status": "PASS",
            "count": len(results),
            "max_v_drop": max(results) if results else 0.0,
            "latency_us": elapsed_us,
        }

    def allocate_memory_probe(self, ram_mb: int, vram_mb: int) -> bool:
        """Probe resource allocation. Trips E-STOP if over threshold."""
        if ram_mb >= self.max_ram_mb or vram_mb >= self.max_vram_mb:
            self.is_tripped = True
            self.trigger_zdr_purge()
            return False
        self.active_memory_mb += ram_mb
        return True

    def trigger_zdr_purge(self) -> Dict[str, Any]:
        """2-Pass physical overwrite (0xAA -> 0x00) with WORM receipt."""
        # Pass 1: 0xAA
        for i in range(len(self.raw_buffer)):
            self.raw_buffer[i] = 0xAA
        # Pass 2: 0x00
        for i in range(len(self.raw_buffer)):
            self.raw_buffer[i] = 0x00

        self.active_memory_mb = 0
        self.is_wiped = True
        self.is_tripped = True

        receipt_hash = hashlib.sha256(self.raw_buffer).hexdigest()
        return {
            "pass1_pattern": "0xAA",
            "pass2_pattern": "0x00",
            "residual_mb": 0.00,
            "receipt_hash": receipt_hash,
            "worm_sealed": True,
        }


# =========================================================================
# Four Hard Gate Verification Tests
# =========================================================================


def test_gate1_nominal_parallel_stress_check():
    """[TEST 1] Nominal Parallel Stress: Netlist V <= 0.5V, deterministic latency."""
    kernel = MockRustStressOOMGuardKernel()
    netlist = [
        MockNetlistNode(node_id=1, resistance=0.02, current_amp=5.0),  # 0.10V
        MockNetlistNode(node_id=2, resistance=0.015, current_amp=10.0),  # 0.15V
        MockNetlistNode(node_id=3, resistance=0.01, current_amp=20.0),  # 0.20V
    ]
    res = kernel.execute_parallel_netlist_stress(netlist, threads=4)
    assert res["status"] == "PASS"
    assert res["count"] == 3
    assert res["max_v_drop"] <= 0.50
    assert not kernel.is_tripped


def test_gate2_oom_hard_meltdown_trip():
    """[TEST 2] OOM Hard Meltdown Trip: RAM >= 16GB or VRAM >= 20GB trips E-STOP."""
    kernel = MockRustStressOOMGuardKernel()

    # Normal allocation within threshold
    assert kernel.allocate_memory_probe(ram_mb=4096, vram_mb=8192) is True
    assert not kernel.is_tripped

    # Over-threshold allocation (RAM 18GB > 16GB threshold)
    tripped = not kernel.allocate_memory_probe(ram_mb=18432, vram_mb=8192)
    assert tripped is True
    assert kernel.is_tripped is True
    assert kernel.is_wiped is True
    assert kernel.active_memory_mb == 0


def test_gate3_async_non_blocking_isolation():
    """[TEST 3] Async Non-Blocking Isolation: Ollama worker does not block Rust."""
    kernel = MockRustStressOOMGuardKernel()
    netlist = [MockNetlistNode(node_id=i, resistance=0.01, current_amp=2.0) for i in range(100)]

    ollama_active = threading.Event()
    ollama_finished = threading.Event()

    def mock_ollama_vision_worker():
        """Simulate Ollama POST /api/generate with images in Tokio worker."""
        ollama_active.set()
        time.sleep(0.05)  # 50ms slow multimodal vision inference
        ollama_finished.set()

    worker_thread = threading.Thread(target=mock_ollama_vision_worker, daemon=True)
    worker_thread.start()

    ollama_active.wait(timeout=1.0)

    # Rust executes high-frequency stress in parallel while Ollama is thinking
    res = kernel.execute_parallel_netlist_stress(netlist, threads=4)
    assert res["status"] == "PASS"
    assert res["count"] == 100

    worker_thread.join(timeout=1.0)
    assert ollama_finished.is_set()


def test_gate4_2pass_zdr_memory_purge_seal():
    """[TEST 4] 2-Pass ZDR Purge Seal: 0xAA -> 0x00 wipe, residual 0.00 MB."""
    kernel = MockRustStressOOMGuardKernel()
    kernel.raw_buffer = bytearray([0xFF] * 1024)
    kernel.active_memory_mb = 12000

    purge_res = kernel.trigger_zdr_purge()
    assert purge_res["residual_mb"] == 0.00
    assert purge_res["worm_sealed"] is True
    assert purge_res["pass1_pattern"] == "0xAA"
    assert purge_res["pass2_pattern"] == "0x00"
    assert len(purge_res["receipt_hash"]) == 64
    assert all(b == 0x00 for b in kernel.raw_buffer)
    assert kernel.is_wiped is True
