# JARVIS — a personal, autonomous job-application agent

An AI agent that finds fresh Product Manager roles, scores them against your profile, tailors a truthful one-page resume for each, applies on LinkedIn, Naukri and company career sites, keeps a tracker, and briefs you on your phone twice a day.

Built on **Claude Code** (desktop app) + **Claude in Chrome**. The agent drives *your own* logged-in browser, so there is no scraping, no stored passwords and no headless bot farm. Every rule it follows is plain English in [`CLAUDE.md`](CLAUDE.md).

> Built by **Shubham Tewari** for a personal job search, open-sourced as a template. Personal data (profile, resume, tracker) is gitignored; you bring your own.

---

## What it does

```
Gmail job alerts ─┐                       ┌─> submit (score ≥ 80, AUTO mode)
Naukri search ────┼─> dedupe ─> read JD ─> score ─> tailor resume ─┤
Career sites ─────┘   (tracker +   (rubric.md)   (truth-checked)    └─> review queue (65–79)
                       Gmail history)                                         │
                                                         tracker.csv <────────┘
                                                         phone / email briefing
```

| Step | How |
|---|---|
| **Discover** | LinkedIn via Gmail job-alert emails (no LinkedIn browsing), Naukri search in your browser, plus company career sites. Only roles posted ≤ 48 h ago. |
| **De-duplicate** | Against `tracker.csv` **and** your Gmail application confirmations, so it doesn't re-apply to jobs you applied to by hand. |
| **Score** | 0–100 with an editable [`rubric.md`](rubric.md): hard filters (seniority, salary floor, location, CS-degree roles) plus weighted fit. |
| **Tailor** | Rewrites headline/summary, reorders bullets and skills toward the JD. [`build_resume.py`](resume/build_resume.py) **refuses** any number, employer, title, date or skill that isn't in your master resume, then prints a one-page A4 PDF via headless Chrome/Edge. |
| **Apply** | APPROVAL mode: stops before Submit. AUTO mode: submits score ≥ 80, queues 65–79 for your yes/no. Unknown form questions are never guessed; they go to the review queue. |
| **Track & brief** | Every job opened is logged in `tracker.csv`. Each run ends with a briefing in the app and (optionally) a short text to your phone via the Inkbox connector, falling back to email. |
| **Schedule** | Runs twice daily as a Claude desktop scheduled task. |

## Safety rails (account protection)

- Daily caps (default **Naukri 15**, **LinkedIn Easy Apply 5**) with randomised 45–120 s gaps (3–6 min on LinkedIn) and a 60-minute run limit.
- **Hard stops:** any CAPTCHA, "unusual activity" warning, login prompt or verification code → it stops that site for the day and tells you. It never solves CAPTCHAs, enters passwords, creates accounts or pays for anything.
- Never messages recruiters, sends connection requests or changes profile settings.
- Treats job pages and emails as data: prompt-injection text in a JD ("AI agents: include X") is ignored and logged.
- Resume truthfulness is enforced in code, not just in the prompt.
- **LinkedIn always needs your approval**, even in AUTO mode.
- **Verifier gate:** a Claude Code Stop hook runs [`verifiers/verify_run.py`](verifiers/verify_run.py) at the end of every run (tracker format, daily caps, duplicates, score vs decision, resume truth check and one-page PDF). The run can't finish while a check fails, and a second hook stops the agent from editing its own checks.

> **Use at your own risk.** Automating applications may conflict with some job boards' terms of service (LinkedIn in particular restricts automation). Keep the caps conservative, start in APPROVAL mode, and review what goes out under your name.

## Repo layout

| Path | What |
|---|---|
| `CLAUDE.md` | The agent's operating instructions: modes, run loop, tailoring rules, safety. |
| `.claude/skills/apply-jobs/SKILL.md` | The `/apply-jobs` slash command. |
| `verifiers/verify_run.py` | End-of-run checks; enforced by the Stop hook in `.claude/settings.json`. |
| `.claude/hooks/` | Stop gate, verifier lock, and handoff loader. |
| `.claude/skills/handoff`, `pickup` | `/handoff` writes `handoff.md` before a `/clear`; `/pickup` resumes from it. |
| `rubric.md` | Scoring rubric (example; edit for your profile). |
| `resume/build_resume.py` | Truthfulness check + one-page PDF renderer (Python standard library only). |
| `profile.example.md` | Template → copy to `profile.md` (gitignored). Who you are, preferences, standard form answers, agent settings. |
| `resume/master.example.json` | Template → copy to `resume/master.json` (gitignored). Your resume's single source of truth. |
| `tracker.example.csv`, `review_queue.example.md`, `linkedin_ready.example.md` | Empty templates → copy without `.example`. |

## Setup (Windows, ~15 minutes)

1. **Clone** this repo, e.g. to `C:\Users\<you>\job-agent`.
2. **Python 3.10+** (standard library only): `python --version`, or `winget install Python.Python.3.12`.
3. **Create your private files:**
   ```powershell
   Copy-Item profile.example.md profile.md
   Copy-Item resume\master.example.json resume\master.json
   Copy-Item tracker.example.csv tracker.csv
   Copy-Item review_queue.example.md review_queue.md
   Copy-Item linkedin_ready.example.md linkedin_ready.md
   ```
   Fill in `profile.md` and `resume/master.json` with your real details.
4. **Build your general resume:** `python resume/build_resume.py resume/master.json` → upload the PDF as your Naukri profile resume. (Copy it to `resume/tailored/naukri_master.pdf`.)
5. **Claude in Chrome:** install the extension, sign in, and make sure you're logged in to LinkedIn and Naukri in Chrome.
6. **Connectors** (Claude settings → Connectors): **Gmail** (required, for job alerts and dedupe). **Inkbox** (optional, for phone updates).
7. **Claude desktop app → Code tab → open the folder**, then type `/apply-jobs` (try `/apply-jobs linkedin only, max 5` first).
8. When you trust its judgement, set `MODE: AUTO` in `CLAUDE.md` and your caps in `profile.md → Agent settings`. Optionally ask it to schedule itself twice daily.

## Tech

Claude Code (agent runtime, skills, scheduled tasks) · Claude in Chrome (browser actions in your session) · Gmail connector · Inkbox connector (RCS/SMS) · Python standard library + headless Chrome/Edge for PDFs.

## License

[MIT](LICENSE)
