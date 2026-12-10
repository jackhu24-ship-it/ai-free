import json
import pathlib


def test_status_file_structure():
    status_path = pathlib.Path("PG-MOD-TRI-BRAIN-NEXUS/src/web_studio/status.json")
    data = json.loads(status_path.read_text())
    # Expect top‑level keys
    assert set(data.keys()) == {"cloud", "vision", "muscle"}, "Missing top‑level sections"
    # Cloud section
    assert isinstance(data["cloud"].get("version"), str)
    # Vision confidence should be a number between 0 and 1
    conf = data["vision"].get("confidence")
    assert isinstance(conf, (int, float)) and 0.0 <= conf <= 1.0, "Invalid confidence value"
    # Muscle metrics
    mus = data["muscle"]
    assert isinstance(mus.get("latency_us"), int)
    assert isinstance(mus.get("vram_gb"), (int, float))
    assert mus.get("zdr_status") in {"green", "red", "yellow"}
