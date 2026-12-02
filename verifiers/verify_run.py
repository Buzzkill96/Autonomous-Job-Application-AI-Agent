"""Verify that a JARVIS run left the tracker, caps and resumes in a valid state.

Usage:
    python verifiers/verify_run.py            # checks today's run
    python verifiers/verify_run.py --date 2026-12-02

Exit code 0 = all checks pass, 1 = at least one failed (details on stdout).
Runs automatically from the Stop hook in .claude/settings.json, so a run cannot
end while one of these fails. Standard library only. This folder is locked
against edits by the agent (see .claude/hooks/protect_verifiers.py).
"""
import csv
import importlib.util
import json
import re
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TRACKER = ROOT / "tracker.csv"
PROFILE = ROOT / "profile.md"
MASTER = ROOT / "resume" / "master.json"

COLUMNS = ["date", "site", "company", "title", "location", "posted_age", "applicants", "url",
           "score", "decision", "reasons", "resume_file", "status", "notes"]
DECISIONS = {"apply", "review", "skip", ""}
STATUSES = {"prepared", "submitted", "queued", "skipped", "blocked"}
DEFAULT_CAPS = {"naukri": 15, "linkedin": 5}


def norm(s):
    return re.sub(r"\s+", " ", (s or "").strip().lower())


def read_caps():
    """Daily caps from profile.md -> 'Daily caps: Naukri 15, LinkedIn Easy Apply 5'."""
    caps = dict(DEFAULT_CAPS)
    if PROFILE.exists():
        text = PROFILE.read_text(encoding="utf-8")
        line = next((l for l in text.splitlines() if "daily caps" in l.lower()), "")
        m = re.search(r"naukri\D{0,10}(\d+)", line, re.I)
        if m:
            caps["naukri"] = int(m.group(1))
        m = re.search(r"linkedin[^\d]{0,25}(\d+)", line, re.I)
        if m:
            caps["linkedin"] = int(m.group(1))
    return caps


def load_truth_check():
    """Reuse check_truthful() from resume/build_resume.py (needs resume/master.json)."""
    if not MASTER.exists():
        return None
    spec = importlib.util.spec_from_file_location("build_resume", ROOT / "resume" / "build_resume.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.check_truthful


def pdf_pages(path):
    data = path.read_bytes()
    return len(re.findall(rb"/Type\s*/Page(?!s)", data))


def main():
    today = date.today().isoformat()
    if "--date" in sys.argv:
        today = sys.argv[sys.argv.index("--date") + 1]

    if not TRACKER.exists():
        print("SKIP: no tracker.csv yet (nothing to verify)")
        return 0

    fails = []
    with TRACKER.open(encoding="utf-8", newline="") as f:
        rows = list(csv.reader(f))
    if not rows or [c.strip() for c in rows[0]] != COLUMNS:
        print("FAIL tracker.csv header must be exactly:\n  " + ",".join(COLUMNS))
        return 1
    records = []
    for i, r in enumerate(rows[1:], start=2):
        if not any(c.strip() for c in r):
            continue
        if len(r) != len(COLUMNS):
            fails.append(f"tracker.csv line {i}: {len(r)} columns, expected {len(COLUMNS)} (quote fields with commas)")
            continue
        records.append((i, dict(zip(COLUMNS, [c.strip() for c in r]))))

    # 1. Field values are valid.
    for i, r in records:
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", r["date"]):
            fails.append(f"line {i}: date '{r['date']}' is not YYYY-MM-DD")
        if r["status"] not in STATUSES:
            fails.append(f"line {i}: status '{r['status']}' not one of {sorted(STATUSES)}")
        if r["decision"] not in DECISIONS:
            fails.append(f"line {i}: decision '{r['decision']}' not apply/review/skip")
        if r["score"] and not r["score"].isdigit():
            fails.append(f"line {i}: score '{r['score']}' is not a whole number")

    # 2. Score and decision agree; nothing under 65 was submitted.
    for i, r in records:
        if r["score"].isdigit():
            s = int(r["score"])
            if s < 65 and r["status"] == "submitted":
                fails.append(f"line {i}: {r['company']} submitted with score {s} (< 65)")
            if s < 65 and r["decision"] in ("apply", "review"):
                fails.append(f"line {i}: {r['company']} score {s} should be decision 'skip'")

    # 3. No duplicate submissions (same URL, or same company + title).
    seen = {}
    for i, r in records:
        if r["status"] != "submitted" or "(not in email)" in r["title"] or "already applied" in norm(r["notes"]):
            continue
        for key in filter(None, [norm(r["url"]), norm(r["company"]) + "|" + norm(r["title"])]):
            if key in seen:
                fails.append(f"line {i}: duplicate submission of {r['company']} / {r['title']} (first on line {seen[key]})")
                break
            seen[key] = i

    # 4. Daily caps.
    caps = read_caps()
    for site, cap in caps.items():
        n = sum(1 for _, r in records if r["date"] == today and r["status"] == "submitted"
                and site in norm(r["site"]))
        if n > cap:
            fails.append(f"{site}: {n} submitted on {today}, over the daily cap of {cap}")

    # 5. Today's submitted resumes exist, pass the truth check and are one page.
    check = load_truth_check()
    for i, r in records:
        # Only rows JARVIS scored itself (manual applies have no score), not Naukri, not "already applied".
        if (r["date"] != today or r["status"] != "submitted" or "naukri" in norm(r["site"])
                or not r["score"].isdigit() or "already applied" in norm(r["notes"])):
            continue
        rf = r["resume_file"]
        if not rf or "n/a" in rf.lower():
            fails.append(f"line {i}: {r['company']} was submitted with no tailored resume_file")
            continue
        p = (ROOT / rf) if not Path(rf).is_absolute() else Path(rf)
        if not p.exists():
            p = ROOT / "resume" / "tailored" / Path(rf).name
        pdf, js = p.with_suffix(".pdf"), p.with_suffix(".json")
        if not pdf.exists():
            fails.append(f"line {i}: resume PDF not found for {r['company']}: {rf}")
        elif pdf_pages(pdf) > 1:
            fails.append(f"line {i}: {pdf.name} is {pdf_pages(pdf)} pages, must be 1")
        if check and js.exists():
            errs = check(json.loads(js.read_text(encoding="utf-8")))
            for e in errs:
                fails.append(f"line {i}: {js.name} fails truth check: {e}")

    if fails:
        print(f"FAIL {len(fails)} check(s):")
        for f_ in fails:
            print("  -", f_)
        return 1
    print(f"PASS {len(records)} tracker rows; caps {caps}; date {today}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
