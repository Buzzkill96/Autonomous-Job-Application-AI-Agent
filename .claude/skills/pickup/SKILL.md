---
name: pickup
description: Resume work in a fresh session from handoff.md, checking it against the files on disk and treating its failed approaches as ruled out.
disable-model-invocation: true
---

1. Read `handoff.md` in the project root. If it does not exist, say so and stop.

2. Check it against reality. Run `git status`, `git diff --stat` and `git log -5 --oneline`,
   and open the files listed under "Files involved". The handoff may be stale: where it and the
   disk disagree, the disk wins. Note every discrepancy.

3. Reply with this brief, and nothing longer:

   - **Goal:** ...
   - **Current state:** ...
   - **Ruled out (won't try again):** every item from section 5, verbatim
   - **Discrepancies:** handoff vs disk, or "none"
   - **Next step:** ...

4. Treat the ruled-out list as hard constraints. If a fix you are about to try resembles one
   of them, stop and explain what is materially different before trying it.

5. Start on the next step.
