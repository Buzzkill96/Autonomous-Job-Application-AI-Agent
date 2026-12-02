"""SessionStart hook (after /clear): load handoff.md into the fresh session's context."""
import os
import sys
from pathlib import Path

f = Path(os.environ.get("CLAUDE_PROJECT_DIR", ".")) / "handoff.md"
if f.exists():
    sys.stdout.reconfigure(encoding="utf-8")
    print("A handoff.md from the previous session is below. Before doing anything else, verify it")
    print("against the files on disk (disk wins), and treat every 'DO NOT REPEAT' item as ruled out.")
    print("----- handoff.md -----")
    print(f.read_text(encoding="utf-8"))
