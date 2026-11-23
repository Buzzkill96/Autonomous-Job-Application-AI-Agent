---
name: apply-jobs
description: Run one job-application session on LinkedIn, Naukri and company career sites for Product Manager roles using the candidate's logged-in Chrome. Use when the user says "apply to jobs", "run the job agent", or /apply-jobs.
---
1. Read CLAUDE.md, profile.md, rubric.md, tracker.csv. Note the current MODE and how many applications were submitted today.
2. Load the Claude in Chrome tools (read the chrome-browser skill first) and open a NEW tab. Don't touch the candidate's other tabs.
3. Follow the "Run loop" in CLAUDE.md exactly, including the tailoring rules and safety limits.
4. If the user passed arguments (e.g. "linkedin only", "bangalore", "max 5"), apply them as extra limits on this run.
5. Finish with the end-of-run summary and the list of anything waiting in review_queue.md.
