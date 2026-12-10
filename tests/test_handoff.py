import json
import os
import subprocess
import sys


def run_handoff_daemon(watch_dir, handoff_file, repo_root):
    # Launch daemon in background, let it run briefly then terminate
    proc = subprocess.Popen(
        [
            sys.executable,
            os.path.join(
                "PG-MOD-TRI-BRAIN-NEXUS", "src", "daemon", "auto_handoff", "auto_handoff.py"
            ),
            "--watch-dir",
            watch_dir,
            "--handoff-file",
            handoff_file,
            "--repo-root",
            repo_root,
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    return proc


def test_auto_handoff(tmp_path):
    # Setup temporary watch dir and handoff file
    watch_dir = tmp_path / "watch"
    watch_dir.mkdir()
    handoff_file = tmp_path / "handoff.md"
    handoff_file.touch()
    repo_root = str(tmp_path)

    # Start daemon
    daemon = run_handoff_daemon(str(watch_dir), str(handoff_file), repo_root)
    # Create a temporary artifact file
    artifact = watch_dir / "artifact.txt"
    artifact.write_text("test content")
    # Wait a moment for daemon to process
    import time

    time.sleep(2)
    # Stop daemon
    daemon.terminate()
    daemon.wait()
    # Verify handoff entry exists and has correct SHA256
    lines = handoff_file.read_text().strip().splitlines()
    assert len(lines) == 1, "Expected one handoff entry"
    entry = json.loads(lines[0])
    import hashlib

    expected_digest = hashlib.sha256(b"test content").hexdigest()
    assert entry["sha256"] == expected_digest, "SHA256 mismatch"
    assert os.path.basename(entry["path"]).endswith("artifact.txt"), "Path mismatch"
