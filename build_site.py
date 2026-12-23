#!/usr/bin/env python3
"""Builds the static live demo (index.html) from the catalog and a progress file.

Standard library only, no network. The catalog and progress data are embedded in the
page as JSON, so index.html works on GitHub Pages and when opened straight from disk.

    python3 build_site.py            # writes index.html from data/sample_progress.json
    python3 build_site.py --check    # exits 1 if index.html is out of date
"""
import argparse
import html
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
from catalog import certs_by_id, load_catalog  # noqa: E402
from tracker import load_state, next_milestone, prereqs_met  # noqa: E402
from transitions import STATUSES, mermaid  # noqa: E402

SAMPLE_PROGRESS = ROOT / "data" / "sample_progress.json"
OUTPUT = ROOT / "index.html"
REPO_URL = "https://github.com/imatejada1989-pixel/ai-security-cert-roadmap"

CATEGORY_LABELS = {
    "foundation": "Foundation",
    "offensive": "Offensive security",
    "business-framework": "Business framework",
    "cloud": "Cloud security",
    "management": "Management",
    "ai-security": "AI security",
    "ai-governance": "AI governance",
    "ai-security-resource": "Free resource",
    "ai-governance-resource": "Free resource",
}


def money(value):
    if value is None:
        return None
    return f"${value:,.0f}"


def cost_text(cert):
    exam = money(cert.get("exam_usd"))
    lo, hi = money(cert.get("training_usd_low")), money(cert.get("training_usd_high"))
    parts = []
    parts.append(f"Exam {exam}" if exam is not None else "Exam price not published")
    if lo is not None or hi is not None:
        if lo == hi or hi is None:
            train = lo
        elif lo is None:
            train = hi
        else:
            train = f"{lo}-{hi}"
        parts.append("training included" if train == "$0" else f"training {train}")
    return ", ".join(parts)


def hours_text(cert):
    sh = cert.get("study_hours")
    if not sh:
        return "Study hours not estimated"
    return f"{sh['low']}-{sh['high']} study hours (estimate)"


def groups(catalog):
    certs = certs_by_id(catalog)
    out, placed = [], set()
    for ph in catalog["phases"]:
        ids = list(ph.get("free_resources") or []) + list(ph["cert_ids"])
        out.append({
            "id": ph["id"],
            "name": ph["name"],
            "goal": ph.get("goal", ""),
            "optional": bool(ph.get("optional")),
            "cert_ids": ids,
        })
        placed.update(ids)
    rest = [c["id"] for c in catalog["certifications"] if c["id"] not in placed]
    if rest:
        out.append({
            "id": "Other",
            "name": "Other certifications in the catalog",
            "goal": "Not on the core path. Alternatives or later options.",
            "optional": True,
            "cert_ids": rest,
        })
    for g in out:
        for cid in g["cert_ids"]:
            if cid not in certs:
                raise SystemExit(f"unknown cert id {cid} in group {g['id']}")
    return out


def next_steps(state, catalog, limit=4):
    certs = certs_by_id(catalog)
    by_id = {m["id"]: m for m in state["milestones"]}
    steps, seen = [], set()
    first, why = next_milestone(state, catalog)
    if first:
        steps.append((first["id"], why))
        seen.add(first["id"])
    for m in state["milestones"]:
        if m["status"] in ("scheduled", "studying") and m["id"] not in seen:
            steps.append((m["id"], f"already {m['status']}"))
            seen.add(m["id"])
    for ph in catalog["phases"]:
        for cid in ph["cert_ids"]:
            if len(steps) >= limit:
                break
            m = by_id.get(cid)
            if not m or cid in seen or m["status"] == "passed" or certs[cid].get("optional") or ph.get("optional"):
                continue
            ok, _ = prereqs_met(certs[cid], state)
            if ok:
                steps.append((cid, f"next required item in {ph['id']} {ph['name']}"))
                seen.add(cid)
    return steps[:limit]


def e(text):
    return html.escape(str(text), quote=True)


def badge(status):
    return f'<span class="status s-{e(status)}">{e(status)}</span>'


def cert_card(cert, m):
    trackable = bool(cert.get("tracker"))
    status = m["status"] if m else None
    meta = [CATEGORY_LABELS.get(cert.get("category"), cert.get("category", "")), cert["issuer"]]
    if trackable:
        meta += [cost_text(cert), hours_text(cert)]
    else:
        meta.append("Free to read")
    details = []
    if m:
        if m.get("target_date"):
            details.append(f"Target {m['target_date']}")
        if m.get("scheduled_date") and m["status"] == "scheduled":
            details.append(f"Exam {m['scheduled_date']}")
        if m.get("passed_date"):
            details.append(f"Passed {m['passed_date']}")
        if m.get("expires_date"):
            details.append(f"Expires {m['expires_date']}")
        if m.get("credential_level") and m["status"] == "passed" and m["credential_level"] != "full":
            details.append(m["credential_level"])
        if m.get("cpe_required"):
            details.append(f"CPE {m.get('cpe_earned', 0)} of {m['cpe_required']}")
    hp = cert.get("hard_prereqs")
    gate = ""
    if hp:
        opts = list(hp["any_of"]) + list(hp.get("external_options") or [])
        gate = f'<p class="gate">Prerequisite: {e(", ".join(opts))}</p>'
    right = badge(status) if status else '<span class="status s-resource">reading</span>'
    if cert.get("optional") and trackable:
        right += ' <span class="tag">optional</span>'
    if cert.get("availability") and cert["availability"] != "available":
        right += f' <span class="tag">{e(cert["availability"].replace("-", " "))}</span>'
    src = (cert.get("sources") or [{}])[0].get("url")
    name = f'<a href="{e(src)}" rel="noopener">{e(cert["name"])}</a>' if src else e(cert["name"])
    proves = cert.get("proves") or ""
    return (
        f'<article class="card" data-status="{e(status or "resource")}">'
        f'<div class="card-head"><h4>{name}</h4><div class="badges">{right}</div></div>'
        f'<p class="meta">{e(" | ".join(x for x in meta if x))}</p>'
        + (f'<p class="proves">{e(proves)}</p>' if proves else "")
        + gate
        + (f'<p class="dates">{e(" | ".join(details))}</p>' if details else "")
        + "</article>"
    )


CSS = """
:root { --fg:#1f2328; --muted:#59636e; --line:#d1d9e0; --bg:#ffffff; --soft:#f6f8fa; --accent:#0969da; }
* { box-sizing: border-box; }
body { margin:0; font:16px/1.5 -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; color:var(--fg); background:var(--bg); }
main, header, footer { max-width: 1040px; margin: 0 auto; padding: 0 20px; }
header { padding-top: 36px; padding-bottom: 8px; }
h1 { margin: 0 0 6px; font-size: 30px; }
h2 { font-size: 22px; margin: 36px 0 12px; border-bottom: 1px solid var(--line); padding-bottom: 6px; }
h3 { font-size: 18px; margin: 0; }
h4 { font-size: 16px; margin: 0; font-weight: 600; }
a { color: var(--accent); text-decoration: none; }
a:hover { text-decoration: underline; }
.lede { color: var(--muted); margin: 0 0 14px; }
.note { background: #fff8c5; border: 1px solid #d4a72c; border-radius: 6px; padding: 10px 14px; margin: 12px 0; }
.stats { display: grid; grid-template-columns: repeat(auto-fit, minmax(140px, 1fr)); gap: 10px; margin: 14px 0; }
.stat { border: 1px solid var(--line); border-radius: 6px; padding: 10px 12px; background: var(--soft); }
.stat b { display: block; font-size: 24px; }
.stat span { color: var(--muted); font-size: 14px; }
.steps { list-style: none; padding: 0; margin: 0; counter-reset: step; }
.steps li { counter-increment: step; border: 1px solid var(--line); border-radius: 6px; padding: 10px 14px 10px 48px; margin-bottom: 8px; position: relative; }
.steps li::before { content: counter(step); position: absolute; left: 14px; top: 10px; width: 24px; height: 24px; border-radius: 50%; background: var(--fg); color: #fff; text-align: center; line-height: 24px; font-size: 13px; }
.steps .why { color: var(--muted); font-size: 14px; }
.filters { display: flex; flex-wrap: wrap; gap: 6px; margin: 8px 0 4px; }
.filters button { border: 1px solid var(--line); background: var(--soft); border-radius: 999px; padding: 4px 12px; font: inherit; font-size: 14px; cursor: pointer; }
.filters button[aria-pressed="true"] { background: var(--fg); color: #fff; border-color: var(--fg); }
.phase { margin: 18px 0 26px; }
.phase-head { display: flex; flex-wrap: wrap; align-items: baseline; gap: 10px; }
.phase-id { font-weight: 600; color: var(--muted); }
.goal { color: var(--muted); margin: 4px 0 10px; }
.cards { display: grid; grid-template-columns: repeat(auto-fill, minmax(300px, 1fr)); gap: 10px; }
.card { border: 1px solid var(--line); border-radius: 6px; padding: 12px 14px; }
.card-head { display: flex; justify-content: space-between; gap: 10px; align-items: flex-start; }
.badges { white-space: nowrap; }
.meta, .proves, .dates, .gate { margin: 6px 0 0; font-size: 14px; }
.meta, .dates { color: var(--muted); }
.gate { color: #9a6700; }
.status { display: inline-block; border-radius: 999px; padding: 1px 10px; font-size: 13px; border: 1px solid var(--line); background: var(--soft); }
.s-passed { background: #dafbe1; border-color: #4ac26b; }
.s-studying { background: #ddf4ff; border-color: #54aeff; }
.s-scheduled { background: #fff8c5; border-color: #d4a72c; }
.s-expired { background: #ffebe9; border-color: #ff8182; }
.tag { display: inline-block; font-size: 12px; color: var(--muted); border: 1px dashed var(--line); border-radius: 999px; padding: 1px 8px; }
table { border-collapse: collapse; width: 100%; font-size: 14px; }
th, td { border: 1px solid var(--line); padding: 6px 10px; text-align: left; }
th { background: var(--soft); }
pre { background: var(--soft); border: 1px solid var(--line); border-radius: 6px; padding: 12px; overflow-x: auto; font-size: 13px; }
footer { color: var(--muted); font-size: 14px; padding-top: 20px; padding-bottom: 40px; }
.hidden { display: none; }
"""

JS = """
(function () {
  var buttons = document.querySelectorAll(".filters button");
  function apply(filter) {
    buttons.forEach(function (b) { b.setAttribute("aria-pressed", String(b.dataset.filter === filter)); });
    document.querySelectorAll(".card").forEach(function (c) {
      c.classList.toggle("hidden", filter !== "all" && c.dataset.status !== filter);
    });
    document.querySelectorAll(".phase").forEach(function (p) {
      var visible = p.querySelectorAll(".card:not(.hidden)").length;
      p.classList.toggle("hidden", visible === 0);
    });
  }
  buttons.forEach(function (b) { b.addEventListener("click", function () { apply(b.dataset.filter); }); });
})();
"""


def build(progress_path=SAMPLE_PROGRESS):
    catalog = load_catalog()
    state = load_state(progress_path)
    certs = certs_by_id(catalog)
    by_id = {m["id"]: m for m in state["milestones"]}
    is_sample = bool(state.get("sample_data"))
    counts = {s: sum(1 for m in state["milestones"] if m["status"] == s) for s in STATUSES}
    total = len(state["milestones"])

    stats = [f'<div class="stat"><b>{total}</b><span>tracked certifications</span></div>']
    stats += [f'<div class="stat"><b>{counts[s]}</b><span>{e(s)}</span></div>' for s in STATUSES if counts[s] or s in ("passed", "studying", "not-started")]

    steps = []
    for cid, why in next_steps(state, catalog):
        m = by_id[cid]
        steps.append(f'<li><b>{e(certs[cid]["name"])}</b> {badge(m["status"])}<div class="why">{e(why)}</div></li>')

    filters = ['<button type="button" data-filter="all" aria-pressed="true">All</button>']
    filters += [f'<button type="button" data-filter="{e(s)}" aria-pressed="false">{e(s)}</button>' for s in STATUSES if counts[s]]

    phases = []
    for g in groups(catalog):
        cards = "".join(cert_card(certs[cid], by_id.get(cid)) for cid in g["cert_ids"])
        opt = ' <span class="tag">optional</span>' if g["optional"] else ""
        phases.append(
            f'<section class="phase"><div class="phase-head"><span class="phase-id">{e(g["id"])}</span>'
            f'<h3>{e(g["name"])}</h3>{opt}</div><p class="goal">{e(g["goal"])}</p>'
            f'<div class="cards">{cards}</div></section>'
        )

    rows = []
    for m in state["milestones"]:
        c = certs[m["id"]]
        when = m.get("passed_date") or (m.get("scheduled_date") if m["status"] == "scheduled" else None) or m.get("target_date") or ""
        rows.append(f'<tr><td>{e(c["name"])}</td><td>{e(c["issuer"])}</td><td>{badge(m["status"])}</td><td>{e(when)}</td></tr>')

    sample_suffix = " (sample)" if is_sample else ""
    sample_note = ""
    if is_sample:
        sample_note = (
            '<p class="note"><b>Sample data.</b> Every status, date and note on this page comes from '
            '<code>data/sample_progress.json</code>, a made-up example of progress. It is not anyone\'s real progress. '
            'The certification details (issuers, costs, prerequisites) are real public information, read on '
            f'{e(catalog.get("as_of", ""))}.</p>'
        )

    close_tag = "<" + chr(92) + "/"
    data_blob = json.dumps({"catalog_as_of": catalog.get("as_of"), "progress": state}, ensure_ascii=False).replace("</", close_tag)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>AI Security Certification Roadmap</title>
<link rel="icon" href="data:,">
<style>{CSS}</style>
</head>
<body>
<header>
<h1>AI Security Certification Roadmap</h1>
<p class="lede">A catalog, phased roadmap and progress tracker for {len(catalog["certifications"])} AI security and security certifications and free resources. This page is a static view generated by <code>build_site.py</code> from <code>data/certifications.json</code> and the progress file.</p>
{sample_note}
</header>
<main>
<h2>Progress overview{" (sample data)" if is_sample else ""}</h2>
<div class="stats">{"".join(stats)}</div>

<h2>Next recommended steps</h2>
<p class="lede">Chosen by the same rules as <code>python3 src/tracker.py next</code>: work already in progress first, then the first open required certification in phase order whose prerequisites are met.</p>
<ol class="steps">{"".join(steps)}</ol>

<h2>Roadmap by phase</h2>
<div class="filters" role="group" aria-label="Filter by status">{"".join(filters)}</div>
{"".join(phases)}

<h2>All tracked certifications</h2>
<table>
<thead><tr><th>Certification</th><th>Issuer</th><th>Status{sample_suffix}</th><th>Date</th></tr></thead>
<tbody>{"".join(rows)}</tbody>
</table>

<h2>Status rules</h2>
<p class="lede">Each certification moves through these states. Booking an exam needs the owner's explicit yes, and the tracker never buys or books anything.</p>
<pre>{e(mermaid())}</pre>
</main>
<footer>
<p>Source code: <a href="{REPO_URL}">{REPO_URL}</a>. Python standard library only. Study hours are planning estimates; confirm prices on the vendor pages before spending.</p>
</footer>
<script type="application/json" id="roadmap-data">{data_blob}</script>
<script>{JS}</script>
</body>
</html>
"""


def main(argv=None):
    p = argparse.ArgumentParser(description="Build the static live demo page.")
    p.add_argument("--progress", default=str(SAMPLE_PROGRESS), help="progress JSON (default data/sample_progress.json)")
    p.add_argument("--out", default=str(OUTPUT))
    p.add_argument("--check", action="store_true", help="exit 1 if the output file is out of date")
    args = p.parse_args(argv)
    text = build(args.progress)
    out = Path(args.out)
    if args.check:
        if not out.exists() or out.read_text(encoding="utf-8") != text:
            print(f"{out.name} is out of date; run python3 build_site.py", file=sys.stderr)
            return 1
        print(f"{out.name} is up to date")
        return 0
    out.write_text(text, encoding="utf-8")
    print(f"wrote {out.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
