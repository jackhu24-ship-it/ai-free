"""
Black-box test execution runner for MOD_KICAD_EDA_NEXUS.
"""
import pytest
import sys
import os

if __name__ == "__main__":
    test_file = os.path.join(os.path.dirname(__file__), "test_closure.py")
    retcode = pytest.main(["-v", test_file])
    sys.exit(retcode)
