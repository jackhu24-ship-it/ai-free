import sys
import pytest

if __name__ == "__main__":
    ret = pytest.main(["-v", "tests/closure/test_circuit_analyst_closure.py"])
    sys.exit(ret)
