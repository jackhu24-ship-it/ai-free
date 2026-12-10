import sys
import pytest

if __name__ == "__main__":
    ret = pytest.main(["-v", "tests/closure/test_physical_foundation_closure.py"])
    sys.exit(ret)
