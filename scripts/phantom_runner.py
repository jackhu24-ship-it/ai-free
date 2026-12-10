import sys
import subprocess
from pathlib import Path

REPO = Path(r"C:\Users\user\.gemini\antigravity\worktrees\260803_opencode\lets_get_started")

COMMANDS = {
    "omni": REPO / "02_模組專區_Level2_CommonModules" / "phantom_omni_hand" / "cli.py",
    "pinout": REPO / "02_模組專區_Level2_CommonModules" / "cad_modules" / "autocad_pinout_engine" / "cli.py",
    "phantom": REPO / "phantom_cli.py"
}

def main():
    if len(sys.argv) < 2:
        print("Usage: phantom_runner.py <command> [args...]")
        sys.exit(1)
    cmd = sys.argv[1].lower()
    if cmd not in COMMANDS:
        print(f"Unknown command: {cmd}")
        sys.exit(1)
    
    script_path = COMMANDS[cmd]
    if not script_path.exists():
        print(f"Target script not found: {script_path}")
        sys.exit(1)
    
    # Run target python script passing through all remaining arguments
    res = subprocess.run([sys.executable, str(script_path)] + sys.argv[2:])
    sys.exit(res.returncode)

if __name__ == "__main__":
    main()
