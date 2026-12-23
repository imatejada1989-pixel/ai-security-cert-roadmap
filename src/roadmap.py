#!/usr/bin/env python3
"""Generate data/roadmap.md from data/certifications.json. Standard library only.

Run `python3 src/roadmap.py` to rewrite the file. A test checks the committed file is current,
so the roadmap numbers cannot drift from the catalog.
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from catalog import ROOT, certs_by_id, load_catalog  # noqa: E402

DEFAULT_HOURS = 9.0
WEEKS_PER_MONTH = 4.345


def usd(x):
    return f"${x:,.0f}"


def cert_costs(cert):
    """Return (low, high, has_unknown). Unknown parts count as 0 and flag the row."""
    exam = cert.get("exam_usd")
    t_lo, t_hi = cert.get("training_usd_low"), cert.get("training_usd_high")
    unknown = exam is None or t_lo is None
    lo = (exam or 0) + (t_lo or 0)
    hi = (exam or 0) + (t_hi if t_hi is not None else (t_lo or 0))
    return lo, hi, unknown


def cert_months(cert, hours_per_week):
    sh = cert.get("study_hours")
    if not sh:
        return None
    return (sh["low"] + sh["high"]) / 2 / hours_per_week / WEEKS_PER_MONTH


def build(catalog, hours_per_week=DEFAULT_HOURS):
    certs = certs_by_id(catalog)
    L = []
    w = L.append
    w("# Roadmap: AI security certifications for a security services company")
    w("")
    w(f"Generated from `data/certifications.json` (prices read {catalog['as_of']}). Do not edit by hand; run `python3 src/roadmap.py`.")
    w("")
    w(f"Assumes **{hours_per_week:g} study hours a week**. Change it: `python3 src/roadmap.py --hours 10`.")
    w("Study hours are this project's planning estimates. Costs are US dollars and cover exam fees plus the training prices that were found.")
    w("A cost marked `+?` has a part nobody published, so the real figure is higher. Retakes, ISACA/IAPP membership dues and taxes are not included.")
    w("Nothing here is bought or booked. Each exam booking needs Ymairis's explicit yes.")
    w("")
    w("## Phases")
    w("")
    w("| Phase | What | Study months | Exam + known training | Running total (core path) |")
    w("|---|---|---|---|---|")
    run_lo = run_hi = 0.0
    run_q = False
    detail = []
    for ph in catalog["phases"]:
        months = ph.get("fixed_months", 0.0)
        lo = hi = 0.0
        q = False
        names = []
        for cid in ph["cert_ids"]:
            c = certs[cid]
            clo, chi, unk = cert_costs(c)
            lo += clo
            hi += chi
            q = q or unk
            m = cert_months(c, hours_per_week)
            months += m or 0
            names.append(c["name"])
        optional = ph.get("optional", False)
        if not optional:
            run_lo += lo
            run_hi += hi
            run_q = run_q or q
        cost = "$0" if hi == 0 and not q else (usd(lo) if lo == hi else f"{usd(lo)}-{usd(hi)}") + (" +?" if q else "")
        running = "optional, not counted" if optional else (usd(run_lo) if run_lo == run_hi else f"{usd(run_lo)}-{usd(run_hi)}") + (" +?" if run_q else "")
        what = ph["name"] + (" (optional)" if optional else "")
        w(f"| {ph['id']} | {what}: {', '.join(names) if names else 'free reading'} | {months:.1f} | {cost} | {running} |")
        detail.append((ph, months))
    w("")
    w("Months are study time only. Experience clocks (CISSP's 5 years, CISM's 5 years) run on the calendar and do not shorten with more study.")
    w("")
    w("## Phase details")
    for ph, months in detail:
        w("")
        w(f"### {ph['id']}: {ph['name']}" + (" (optional)" if ph.get("optional") else ""))
        w("")
        w(f"Goal: {ph['goal']}  ")
        w(f"{ph['notes']}")
        for rid in ph.get("free_resources", []):
            r = certs[rid]
            w(f"- Free: {r['name']} ({r['sources'][0]['url']})")
        if ph["cert_ids"]:
            w("")
            w("| Cert | Exam | Training found | Study hrs (est.) | Months | Renewal | Source |")
            w("|---|---|---|---|---|---|---|")
        for cid in ph["cert_ids"]:
            c = certs[cid]
            exam = "unknown" if c.get("exam_usd") is None else ("included in course" if c["exam_usd"] == 0 else usd(c["exam_usd"]))
            lo, hi = c.get("training_usd_low"), c.get("training_usd_high")
            train = "unknown" if lo is None else (usd(lo) if lo == hi else f"{usd(lo)}-{usd(hi)}")
            sh = c.get("study_hours")
            hrs = f"{sh['low']}-{sh['high']}" if sh else "unknown"
            mo = cert_months(c, hours_per_week)
            r = c.get("renewal") or {}
            bits = []
            if r.get("validity_years"):
                bits.append(f"{r['validity_years']} yr")
            if r.get("cpe_required"):
                bits.append(f"{r['cpe_required']} CPE/{r['cpe_cycle_years']} yr")
            if r.get("cycle_fee_usd"):
                bits.append(f"{usd(r['cycle_fee_usd'])}/cycle")
            if r.get("annual_fee_usd"):
                bits.append(f"{usd(r['annual_fee_usd'])}/yr")
            renew = ", ".join(bits) or "unknown"
            src = c["sources"][c["cost_source"]]["url"] if c.get("cost_source") is not None else c["sources"][0]["url"]
            w(f"| {c['name']} | {exam} | {train} | {hrs} | {f'{mo:.1f}' if mo else '?'} | {renew} | {src} |")
    w("")
    w("## Gates that cannot be skipped")
    w("")
    for c in catalog["certifications"]:
        hp = c.get("hard_prereqs")
        if hp:
            opts = hp["any_of"] + (hp.get("external_options") or [])
            w(f"- **{c['name']}** needs one of: {', '.join(opts)}.")
    w("- **CISSP**: 5 years of experience for full certification. Passing early makes you an Associate of ISC2 with 6 years to finish (US $50 a year until upgraded).")
    w("- **CISM**: certified only after 5 years of security management experience (waivers up to 2 years), applied for within 5 years of passing.")
    w("")
    w("## Business side beyond certificates")
    for b in catalog["business_side"]:
        w("")
        w(f"**{b['topic']}.** {b['summary']}")
        for s in b["sources"]:
            w(f"- [{s['tier']}] {s['url']} (read {s['read_on']})")
    w("")
    w("## Unknowns (nothing here was guessed)")
    w("")
    for c in catalog["certifications"]:
        for u in c.get("unknowns", []):
            w(f"- {c['name']}: {u}")
    for b in catalog["business_side"]:
        for u in b.get("unknowns", []):
            w(f"- {b['topic']}: {u}")
    w("")
    w("## Not researched yet")
    w("")
    for n in catalog["not_researched"]:
        w(f"- {n}")
    w("")
    return "\n".join(L)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    p.add_argument("--hours", type=float, default=DEFAULT_HOURS)
    p.add_argument("--out", default=str(ROOT / "data" / "roadmap.md"))
    p.add_argument("--stdout", action="store_true")
    args = p.parse_args(argv)
    text = build(load_catalog(), args.hours)
    if args.stdout:
        print(text)
    else:
        Path(args.out).write_text(text, encoding="utf-8")
        print(f"wrote {args.out}")


if __name__ == "__main__":
    main()
