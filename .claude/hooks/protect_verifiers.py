"""PreToolUse hook: stop the agent from editing its own checks.

Blocks Edit/Write/MultiEdit on verifiers/, these hooks, and the truth check in
resume/build_resume.py. Exit 2 refuses the edit and tells Claude why.
The candidate can still edit these files by hand.
"""
import json
import sys

try:
    data = json.load(sys.stdin)
except Exception:
    sys.exit(0)
path = (data.get("tool_input", {}).get("file_path") or "").replace("\\", "/")
locked = ("/verifiers/", "/.claude/hooks/", "/.claude/settings.json", "/resume/build_resume.py")
if any(p in path for p in locked):
    print(f"{path} is locked: it is one of JARVIS's own checks. Fix the data or the "
          "resume instead. Ask the candidate if you think a check itself is wrong.", file=sys.stderr)
    sys.exit(2)
sys.exit(0)
