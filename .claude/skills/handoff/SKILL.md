---
name: handoff
description: Write handoff.md (goal, state, files, changes, failures, next step) so a fresh session can continue without repeating mistakes. Run before /clear or ending a long session.
disable-model-invocation: true
argument-hint: "[optional: what the next session should focus on]"
---

Write `handoff.md` in the project root, replacing any existing one. A fresh session with
no memory of this conversation will rely on it, so it must be accurate, not optimistic.

## First, check reality

Do not write from memory alone. Run `git status`, `git diff --stat` and `git log -5 --oneline`,
and re-run the last relevant test or command if it is quick. Disk wins over the conversation.

## Then write exactly these six sections

```markdown
# Handoff — <YYYY-MM-DD HH:MM>

## 1. Goal
One or two sentences: what "done" means, and how it is verified.

## 2. Where things stand
- Working: ...
- Broken: ... (exact error, and the command that shows it)
- Unverified: ...

## 3. Files involved
- `path/to/file` — its role in this task

## 4. What changed
- `path/to/file` — what changed and why (committed / uncommitted)

## 5. What failed + why — DO NOT REPEAT
- ❌ DO NOT REPEAT: <approach>
  - Evidence: <error message or test output>
  - Why it failed: <root cause, or "unknown">
- Disproven assumptions: <things we believed that turned out false>
- Open questions: <ideas not yet tried or not conclusively ruled out>

## 6. Next step
One concrete action, and how to tell it worked.
```

## Rules

- Every attempt that did not work goes in section 5 with its evidence. Do not soften it
  ("partially worked", "might work with tweaks"). If you are unsure whether it failed, put it
  under Open questions instead.
- Name real files, functions, commands and error text. No narrative or apologies.
- Keep it under about 80 lines.
- Extra focus from the user, if any: $ARGUMENTS

## When done

Print sections 5 and 6 back to the user and ask them to confirm the "DO NOT REPEAT" list is
complete. Then tell them to run `/clear` and `/pickup`.
