#!/usr/bin/env python3
"""Weekly study plan generator. Standard library only, no network.

Input: hours per week and a milestone (a catalog cert id, or 'current' to use the tracker's next item).
Output: a week-by-week markdown plan. Study hours come from the catalog and are planning estimates,
so override them with --total-hours or --hours-mode when you know better.
"""
import argparse
import math
import sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from catalog import certs_by_id, load_catalog, mid_hours, parse_date  # noqa: E402

STAGE_SPLIT = (("Learn", 0.60), ("Practice", 0.25), ("Review", 0.15))
MAX_HOURS_PER_WEEK = 40


class PlanError(Exception):
    pass


def total_hours_for(cert, mode="mid", override=None):
    if override is not None:
        if override <= 0:
            raise PlanError("total hours must be positive")
        return float(override)
    hours = mid_hours(cert, mode)
    if hours is None:
        raise PlanError(f"no study-hour estimate for {cert['id']}; pass --total-hours")
    return float(hours)


def build_blocks(cert, total):
    """Split total hours into ordered (stage, label, hours) blocks."""
    learn_h, practice_h, review_h = (total * share for _, share in STAGE_SPLIT)
    topics = cert.get("topics") or []
    blocks = []
    if topics:
        weights = [t.get("weight") for t in topics]
        if all(w is not None for w in weights) and sum(weights) > 0:
            shares = [w / sum(weights) for w in weights]
        else:
            shares = [1 / len(topics)] * len(topics)
        for t, s in zip(topics, shares):
            blocks.append(("Learn", t["name"], learn_h * s))
    else:
        blocks.append(("Learn", "Work through the official exam objectives and one main course or book", learn_h))
    blocks.append(("Practice", "Hands-on labs or practice questions, weakest topics first", practice_h))
    blocks.append(("Review", "Full-length practice exam, then fix the gaps it shows", review_h))
    return _round_blocks(blocks, total)


def _round_blocks(blocks, total):
    """Round each block to half an hour and put the rounding drift on the biggest block, so totals hold."""
    rounded = [(st, lb, round(h * 2) / 2) for st, lb, h in blocks]
    drift = round(total * 2) / 2 - sum(h for _, _, h in rounded)
    biggest = max(range(len(rounded)), key=lambda i: rounded[i][2])
    st, lb, h = rounded[biggest]
    rounded[biggest] = (st, lb, h + drift)
    return [b for b in rounded if b[2] > 0]


def schedule(blocks, hours_per_week, buffer_every):
    """Fill weeks in order. Returns a list of weeks; each week is a list of (hours, stage, label)."""
    weeks, current, room = [], [], hours_per_week
    study_weeks_done = 0
    for stage, label, hours in blocks:
        left = hours
        while left > 1e-9:
            put = min(left, room)
            current.append((put, stage, label))
            left -= put
            room -= put
            if room <= 1e-9:
                weeks.append(current)
                study_weeks_done += 1
                current, room = [], hours_per_week
                if buffer_every and study_weeks_done % buffer_every == 0 and (left > 1e-9 or _more(blocks, stage, label)):
                    weeks.append([])  # catch-up week
    if current:
        weeks.append(current)
    return weeks


def _more(blocks, stage, label):
    """True if any block comes after the one with this stage/label."""
    idx = [i for i, b in enumerate(blocks) if b[0] == stage and b[1] == label]
    return bool(idx) and idx[-1] < len(blocks) - 1


def fmt_hours(x):
    s = f"{x:.1f}"
    return s[:-2] if s.endswith(".0") else s


def render(cert, hours_per_week, start=None, mode="mid", total_override=None, buffer_every=6):
    if hours_per_week <= 0 or hours_per_week > MAX_HOURS_PER_WEEK:
        raise PlanError(f"hours per week must be between 0 and {MAX_HOURS_PER_WEEK}")
    total = total_hours_for(cert, mode, total_override)
    weeks = schedule(build_blocks(cert, total), hours_per_week, buffer_every)
    out = [f"# Study plan: {cert['name']}", ""]
    study_weeks = sum(1 for w in weeks if w)
    out.append(f"- Pace: {fmt_hours(hours_per_week)} hours a week")
    out.append(f"- Total study time: {fmt_hours(total)} hours ({'your override' if total_override else mode + ' of the catalog estimate'})")
    out.append(f"- Length: {len(weeks)} weeks ({study_weeks} study weeks, {len(weeks) - study_weeks} catch-up), about {len(weeks) / 4.345:.1f} months")
    if start:
        end = start + timedelta(weeks=len(weeks)) - timedelta(days=1)
        out.append(f"- Dates: {start.isoformat()} to {end.isoformat()}")
    out.append("")
    out.append("| Week | Dates | Hours | What to do |")
    out.append("|---|---|---|---|")
    for i, wk in enumerate(weeks, 1):
        dates = ""
        if start:
            a = start + timedelta(weeks=i - 1)
            dates = f"{a.isoformat()} to {(a + timedelta(days=6)).isoformat()}"
        if not wk:
            out.append(f"| {i} | {dates} | 0 | Catch-up week. Redo what slipped. No new material. |")
            continue
        hrs = sum(h for h, _, _ in wk)
        what = "; ".join(f"{stage}: {label} ({fmt_hours(h)}h)" for h, stage, label in wk)
        out.append(f"| {i} | {dates} | {fmt_hours(hrs)} | {what} |")
    out += ["", "## Before you book anything", ""]
    exam = cert.get("exam_usd")
    cost_line = f"Exam cost on file: ${exam:,.0f}. " if exam else "Exam cost: see catalog notes. "
    out.append(cost_line + (cert.get("cost_notes") or ""))
    out.append("")
    out.append("When the plan is done, **ask Ymairis whether to book the exam**. No purchase, voucher or booking happens without her explicit yes.")
    out.append("")
    out.append("## Sources and estimate")
    out.append("")
    basis = (cert.get("study_hours") or {}).get("basis", "user-supplied hours")
    out.append(f"Study hours basis: {basis}.")
    for s in cert["sources"]:
        out.append(f"- [{s['tier']}] {s['url']} (read {s['read_on']})")
    return "\n".join(out) + "\n"


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    p.add_argument("--milestone", required=True, help="catalog cert id, or 'current'")
    p.add_argument("--hours", type=float, default=9.0, help="study hours per week (default 9)")
    p.add_argument("--start-date", help="YYYY-MM-DD, adds dates to each week")
    p.add_argument("--total-hours", type=float, help="override the catalog study-hour estimate")
    p.add_argument("--hours-mode", choices=("low", "mid", "high"), default="mid")
    p.add_argument("--buffer-every", type=int, default=6, help="insert a catch-up week after every N study weeks (0 = none)")
    p.add_argument("--out", help="write markdown to this file instead of stdout")
    p.add_argument("--tracker-file", help="tracker JSON, used when --milestone is 'current'")
    p.add_argument("--catalog")
    args = p.parse_args(argv)
    catalog = load_catalog(args.catalog)
    certs = certs_by_id(catalog)
    try:
        cid = args.milestone
        if cid == "current":
            from tracker import load_state, next_milestone
            m, why = next_milestone(load_state(args.tracker_file), catalog)
            if not m:
                raise PlanError(why)
            cid = m["id"]
        if cid not in certs:
            raise PlanError(f"unknown milestone '{cid}'")
        start = parse_date(args.start_date) if args.start_date else None
        text = render(certs[cid], args.hours, start, args.hours_mode, args.total_hours, args.buffer_every)
    except (PlanError, ValueError) as err:
        print(f"error: {err}", file=sys.stderr)
        return 2
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")
        print(f"wrote {args.out}")
    else:
        print(text, end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
