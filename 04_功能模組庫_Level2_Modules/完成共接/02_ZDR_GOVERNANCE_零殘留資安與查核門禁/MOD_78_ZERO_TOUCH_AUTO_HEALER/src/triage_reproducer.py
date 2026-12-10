"""
Triage Reproducer
Translates sanitized telemetry into deterministic reproduction test.
Enforces: 'No Repro, No Surgery'
"""

from typing import Dict, Any, Callable


class TriageReproducer:
    """
    Triage Agent: Generates an automated E2E script (Playwright/PyTest style)
    and verifies that it actually fails on the baseline main branch.
    """

    def __init__(self):
        pass

    def generate_repro_test(self, sanitized_telemetry: Dict[str, Any]) -> str:
        """
        Synthesizes a minimal reproduction test script from telemetry.
        """
        incident_id = sanitized_telemetry.get("incident_id", "INC-TEMP")
        intent = sanitized_telemetry.get("extracted_intent", "GENERAL_MALFUNCTION")
        
        script = f'''# Deterministic Repro Test for {incident_id}
# Intent: {intent}

def test_reproduce_incident(app_client):
    # Setup initial state: remaining pills = 5
    initial_remaining = app_client.get_remaining_refills()
    assert initial_remaining == 5
    
    # Trigger action: user orders refill
    response = app_client.request_med_refill()
    assert response["status"] == "SUCCESS"
    
    # Expected outcome: remaining pills should decrement to 4
    updated_remaining = app_client.get_remaining_refills()
    assert updated_remaining == initial_remaining - 1, f"Expected {{initial_remaining - 1}}, got {{updated_remaining}}"
'''
        return script

    def verify_red_light(self, test_runner: Callable[[], bool]) -> bool:
        """
        Runs the reproduction test against the current main branch.
        Rule: Must fail (return False / Red light) to confirm bug is real.
        """
        test_passed = test_runner()
        # If the test passed on main, the bug was NOT reproduced!
        # If the test failed (test_passed is False), Red light confirmed!
        is_red_light_confirmed = not test_passed
        return is_red_light_confirmed
