"""Render a tailored resume JSON to PDF, after checking it against master.json.

Usage:
    python resume/build_resume.py resume/tailored/<slug>.json
Output:
    resume/tailored/<slug>.pdf

Uses only the Python standard library plus your installed Chrome/Edge (headless print-to-pdf).
"""
import html
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
MASTER = json.loads((HERE / "master.json").read_text(encoding="utf-8"))

CHROME_CANDIDATES = [
    os.environ.get("CHROME_PATH", ""),
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    shutil.which("google-chrome") or "",
    shutil.which("chromium") or "",
]


def all_text(obj):
    if isinstance(obj, str):
        return obj
    if isinstance(obj, dict):
        return " ".join(all_text(v) for k, v in obj.items() if not k.startswith("_"))
    if isinstance(obj, list):
        return " ".join(all_text(v) for v in obj)
    return str(obj)


def check_truthful(t):
    """Block anything that isn't backed by master.json."""
    errors = []
    for key in ("name", "contact"):
        if t.get(key) != MASTER[key]:
            errors.append(f"'{key}' must match master exactly")

    master_jobs = {(j["company"], j["role"], j["dates"]) for j in MASTER["experience"]}
    for j in t.get("experience", []):
        if (j.get("company"), j.get("role"), j.get("dates")) not in master_jobs:
            errors.append(f"Unknown/edited job entry: {j.get('company')} / {j.get('role')} / {j.get('dates')}")
    if len(t.get("experience", [])) != len(MASTER["experience"]):
        errors.append("All jobs must stay on the resume (no hiding employment history)")

    master_edu = {(e["school"], e["detail"], e["dates"]) for e in MASTER["education"]}
    for e in t.get("education", []):
        if (e.get("school"), e.get("detail"), e.get("dates")) not in master_edu:
            errors.append(f"Unknown/edited education entry: {e}")

    # Every number in the tailored text must appear in the master text.
    master_text = all_text(MASTER)
    num_re = re.compile(r"\d[\d,.]*\+?%?")
    master_nums = set(num_re.findall(master_text))
    for n in set(num_re.findall(all_text(t))):
        if n not in master_nums:
            errors.append(f"Number '{n}' is not in master.json")

    # Skills must come from master skills.
    master_skills = {s for group in MASTER["skills"].values() for s in group}
    for group, items in t.get("skills", {}).items():
        for s in items:
            if s not in master_skills:
                errors.append(f"Skill '{s}' is not in master.json")
    return errors


def esc(s):
    return html.escape(s)


def render_html(t):
    def bullets(items):
        return "<ul>" + "".join(f"<li>{esc(b)}</li>" for b in items) + "</ul>"

    exp = "".join(
        f"""<div class="job"><div class="row"><b>{esc(j['company'])}</b><span>{esc(j['dates'])}</span></div>
        <div class="row sub"><i>{esc(j['role'])}</i><span>{esc(j['place'])}</span></div>{bullets(j['bullets'])}</div>"""
        for j in t["experience"]
    )
    proj = "".join(
        f"<div class='job'><b>{esc(p['title'])}</b>{bullets(p['bullets'])}</div>" for p in t.get("projects", [])
    )
    edu = "".join(
        f"<div class='row'><span><b>{esc(e['school'])}</b> — {esc(e['detail'])}</span><span>{esc(e['dates'])}</span></div>"
        for e in t["education"]
    )
    skills = "".join(f"<div><b>{esc(g)}:</b> {esc(' • '.join(v))}</div>" for g, v in t["skills"].items())
    sections = {
        "summary": f"<h2>Summary</h2><p>{esc(t['summary'])}</p>",
        "projects": f"<h2>Product Projects</h2>{proj}" if proj else "",
        "experience": f"<h2>Experience</h2>{exp}",
        "education": f"<h2>Education</h2>{edu}",
        "skills": f"<h2>Skills</h2>{skills}",
    }
    order = t.get("section_order", ["summary", "projects", "experience", "education", "skills"])
    body = "".join(sections[s] for s in order if s in sections)
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
@page {{ size: A4; margin: 9mm 12mm; }}
body {{ font-family: Calibri, 'Segoe UI', Arial, sans-serif; font-size: 9.6pt; color:#111; line-height:1.25; }}
h1 {{ font-size: 18pt; margin:0; }} .head p {{ margin:2px 0; }}
h2 {{ font-size: 10.5pt; text-transform: uppercase; letter-spacing: 1px; border-bottom: 1px solid #333; margin: 7px 0 3px; }}
.row {{ display:flex; justify-content:space-between; gap:8px; }} .sub {{ color:#333; }}
ul {{ margin: 2px 0 6px 16px; padding:0; }} li {{ margin-bottom:2px; }} .job {{ margin-bottom:4px; }} p {{ margin:2px 0; }}
</style></head><body>
<div class="head"><h1>{esc(t['name'])}</h1><p>{esc(t['location'])}</p><p><b>{esc(t['headline'])}</b></p>
<p>{esc(' · '.join(t['contact']))}</p></div>{body}</body></html>"""


def to_pdf(html_path, pdf_path):
    chrome = next((c for c in CHROME_CANDIDATES if c and Path(c).exists()), None)
    if not chrome:
        sys.exit("Chrome/Edge not found. Set CHROME_PATH to your chrome.exe.")
    import tempfile
    pdf_path = Path(pdf_path).resolve()
    # Separate profile so headless Chrome doesn't hand off to an already-running Chrome and exit without printing.
    with tempfile.TemporaryDirectory() as profile:
        subprocess.run(
            [chrome, "--headless", "--disable-gpu", "--no-sandbox", "--no-pdf-header-footer",
             f"--user-data-dir={profile}", f"--print-to-pdf={pdf_path}", html_path.resolve().as_uri()],
            check=True, capture_output=True,
        )
    if not pdf_path.exists():
        sys.exit(f"PDF was not written: {pdf_path}")


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    src = Path(sys.argv[1])
    t = json.loads(src.read_text(encoding="utf-8"))
    errors = check_truthful(t)
    if errors:
        print("REFUSED — tailored resume is not backed by master.json:")
        for e in errors:
            print("  -", e)
        sys.exit(1)
    html_path = src.with_suffix(".html")
    html_path.write_text(render_html(t), encoding="utf-8")
    pdf_path = src.with_suffix(".pdf")
    to_pdf(html_path, pdf_path)
    print(f"OK {pdf_path}")


if __name__ == "__main__":
    main()
