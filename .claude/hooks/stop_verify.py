"""Stop hook: JARVIS can't end its turn while verifiers/verify_run.py fails.

Exit 2 blocks the stop and sends the failures back to Claude to fix.
After 5 blocked attempts in one session it lets the run end so a person can look.
"""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

MAX_TRIES = 5
root = Path(os.environ.get("CLAUDE_PROJECT_DIR", Path(__file__).resolve().parents[2]))

try:
    session = json.load(sys.stdin).get("session_id", "default")
except Exception:
    session = "default"
counter = Path(tempfile.gettempdir()) / f"jarvis-verify-{session}"

res = subprocess.run([sys.executable, str(root / "verifiers" / "verify_run.py")],
                     capture_output=True, text=True, cwd=root)
if res.returncode == 0:
    counter.unlink(missing_ok=True)
    sys.exit(0)

n = int(counter.read_text()) + 1 if counter.exists() else 1
counter.write_text(str(n))
out = (res.stdout + res.stderr)[-3000:]
if n >= MAX_TRIES:
    print(f"Verifiers still failing after {MAX_TRIES} attempts. Ending so the candidate can review:\n{out}",
          file=sys.stderr)
    counter.unlink(missing_ok=True)
    sys.exit(0)
print(f"Verifiers failing (attempt {n}/{MAX_TRIES}). Fix tracker.csv or the resume files, "
      f"not the verifiers, then finish the run.\n{out}", file=sys.stderr)
sys.exit(2)
