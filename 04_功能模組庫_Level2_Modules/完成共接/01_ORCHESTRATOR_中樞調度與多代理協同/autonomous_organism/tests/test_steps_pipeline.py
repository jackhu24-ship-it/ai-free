"""
Pytest wrappers for Step 1 and Step 2 of Autonomous Organism.
"""
import sys
from pathlib import Path

_TESTS_DIR = Path(__file__).resolve().parent
if str(_TESTS_DIR) not in sys.path:
    sys.path.insert(0, str(_TESTS_DIR))

from execute_step_1_sensor_ingress import run_step_1_sensor_ingress_verification
from execute_step_2_dream_vaccine_mounting import run_step_2_dream_vaccine_mounting_verification


def test_step_1_vehicle_sensor_ingress():
    assert run_step_1_sensor_ingress_verification() is True


def test_step_2_dream_vaccine_mounting():
    run_step_2_dream_vaccine_mounting_verification()
