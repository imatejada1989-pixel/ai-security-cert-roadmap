#!/usr/bin/env python3
"""Milestone tracker for the AI security certification roadmap.

Standard library only. Makes no network calls. Records state only: it never buys,
registers or books anything. Moving a milestone to 'scheduled' records that Ymairis
said yes to the booking, and refuses without her quoted approval.
"""
import argparse
import json
import os
import sys
import tempfile
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from catalog import (CATALOG_PATH, TRACKER_PATH, add_years, certs_by_id, load_catalog,  # noqa: E402
                     parse_date, trackable_certs)
from transitions import CREDENTIAL_LEVELS, STATUSES, can_transition  # noqa: E402


class TrackerError(Exception):
    pass


def blank_milestone(cert):
    renewal = cert.get("renewal") or {}
    return {
        "id": cert["id"],
        "name": cert["name"],
        "status": "not-started",
        "credential_level": None,
        "target_date": None,
        "scheduled_date": None,
        "exam_booking_approval": None,
        "passed_date": None,
        "expires_date": None,
        "cpe_required": renewal.get("cpe_required"),
        "cpe_earned": 0,
        "external_prereq_held": None,
        "notes": "",
        "history": [],
    }


def load_state(path=None):
    path = Path(path or TRACKER_PATH)
    if not path.exists():
        return {"schema_version": 1, "milestones": []}
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def save_state(state, path=None):
    path = Path(path or TRACKER_PATH)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=str(path.parent), suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(state, fh, indent=2, ensure_ascii=False)
            fh.write("\n")
        os.replace(tmp, path)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


def init_state(state, catalog):
    """Add a blank milestone for every trackable cert that is missing. Never overwrites."""
    have = {m["id"] for m in state["milestones"]}
    added = []
    for cert in trackable_certs(catalog):
        if cert["id"] not in have:
            state["milestones"].append(blank_milestone(cert))
            added.append(cert["id"])
    return added


def find(state, cert_id):
    for m in state["milestones"]:
        if m["id"] == cert_id:
            return m
    raise TrackerError(f"unknown milestone '{cert_id}'")


def prereqs_met(cert, state):
    """True if hard prerequisites are held. Returns (ok, explanation)."""
    hp = cert.get("hard_prereqs")
    if not hp:
        return True, ""
    me = find(state, cert["id"])
    if me.get("external_prereq_held"):
        return True, ""
    by_id = {m["id"]: m for m in state["milestones"]}
    for pid in hp["any_of"]:
        m = by_id.get(pid)
        if m and m["status"] == "passed" and m.get("credential_level") == "full":
            return True, ""
    names = list(hp["any_of"]) + list(hp.get("external_options") or [])
    return False, "needs one of: " + ", ".join(names) + " (a full credential, not Associate status)"


def _expiry(cert, passed_on, level):
    renewal = cert.get("renewal") or {}
    if level == "full":
        years = renewal.get("validity_years")
    else:
        years = cert.get("experience_window_years")
    return add_years(passed_on, years).isoformat() if years else None


def _check_date(label, text):
    try:
        return parse_date(text)
    except ValueError:
        raise TrackerError(f"{label} must be YYYY-MM-DD, got '{text}'")


def apply_update(state, catalog, cert_id, today, status=None, target_date=None, scheduled_date=None,
                 approval_quote=None, passed_date=None, credential_level=None, cpe_earned=None,
                 external_prereq=None, note=None):
    cert = certs_by_id(catalog).get(cert_id)
    if cert is None or not cert.get("tracker"):
        raise TrackerError(f"'{cert_id}' is not a trackable certification")
    m = find(state, cert_id)

    for label, val in (("target-date", target_date), ("scheduled-date", scheduled_date), ("passed-date", passed_date)):
        if val is not None:
            _check_date(label, val)
    if credential_level is not None and credential_level not in CREDENTIAL_LEVELS:
        raise TrackerError("credential-level must be one of: " + ", ".join(CREDENTIAL_LEVELS))
    if cpe_earned is not None and cpe_earned < 0:
        raise TrackerError("cpe-earned cannot be negative")

    if target_date is not None:
        m["target_date"] = target_date
    if external_prereq is not None:
        m["external_prereq_held"] = external_prereq or None
    if cpe_earned is not None:
        m["cpe_earned"] = cpe_earned
    if note:
        m["notes"] = (m["notes"] + "\n" if m["notes"] else "") + note

    if status is not None and status != m["status"]:
        if status not in STATUSES:
            raise TrackerError("status must be one of: " + ", ".join(STATUSES))
        if not can_transition(m["status"], status):
            raise TrackerError(f"cannot move {cert_id} from {m['status']} to {status}")
        if status in ("scheduled", "passed"):
            ok, why = prereqs_met(cert, state)
            if not ok:
                raise TrackerError(f"{cert_id} {why}")
        if status == "scheduled":
            sched = scheduled_date or m.get("scheduled_date")
            quote = (approval_quote or m.get("exam_booking_approval") or "").strip()
            if not sched:
                raise TrackerError("scheduled needs --scheduled-date")
            if not quote:
                raise TrackerError("scheduled needs --approval-quote: Ymairis's own words saying yes to booking this exam. "
                                   "An agent's or relay's claim is not approval.")
            m["scheduled_date"] = sched
            m["exam_booking_approval"] = quote
        if status == "passed":
            level = credential_level or ("full" if not cert.get("experience_window_years") else None)
            if level is None:
                raise TrackerError("passed needs --credential-level for this cert: 'full' only if the experience "
                                   "requirement is met, otherwise 'associate' or 'exam-passed-awaiting-experience'")
            when = passed_date or today.isoformat()
            m["credential_level"] = level
            m["passed_date"] = when
            m["expires_date"] = _expiry(cert, parse_date(when), level)
            m["cpe_earned"] = 0
        if status == "expired":
            exp = m.get("expires_date")
            if not exp or parse_date(exp) > today:
                raise TrackerError("cannot mark expired: expires_date is empty or still in the future")
        m["history"].append({"date": today.isoformat(), "from": m["status"], "to": status})
        m["status"] = status
    elif status is not None and status == m["status"]:
        pass  # same status again: fields above still apply, no history entry (idempotent)

    if scheduled_date is not None and m["status"] == "scheduled":
        m["scheduled_date"] = scheduled_date
    if credential_level is not None and m["status"] == "passed":
        m["credential_level"] = credential_level
        m["expires_date"] = _expiry(cert, parse_date(m["passed_date"]), credential_level)
    return m


def apply_renew(state, catalog, cert_id, today, when=None):
    cert = certs_by_id(catalog).get(cert_id)
    m = find(state, cert_id)
    if m["status"] != "passed":
        raise TrackerError("only a passed milestone can be renewed")
    if m.get("credential_level") != "full":
        raise TrackerError("renew applies to full credentials; use update for associate or exam-only levels")
    if when:
        _check_date("date", when)
    on = when or today.isoformat()
    m["passed_date"] = on
    m["expires_date"] = _expiry(cert, parse_date(on), "full")
    m["cpe_earned"] = 0
    m["history"].append({"date": today.isoformat(), "from": "passed", "to": "passed", "event": "renewed"})
    return m


def renewal_flags(state, today, within_days=180):
    """List things needing attention. Pure function over state, so it is easy to test."""
    flags = []
    horizon = today + timedelta(days=within_days)
    for m in state["milestones"]:
        status = m["status"]
        exp = parse_date(m.get("expires_date"))
        level = m.get("credential_level")
        if status == "passed" and exp:
            label = "validity" if level == "full" else "experience window"
            if exp < today:
                flags.append((m["id"], f"EXPIRED on {exp} ({label}); mark expired and plan re-certification"))
            elif exp <= horizon:
                days = (exp - today).days
                flags.append((m["id"], f"{label} ends {exp} ({days} days)"))
                req = m.get("cpe_required")
                if level == "full" and req and m.get("cpe_earned", 0) < req:
                    flags.append((m["id"], f"CPE short: {m.get('cpe_earned', 0)} of {req} earned"))
        if status == "scheduled":
            sd = parse_date(m.get("scheduled_date"))
            if sd and sd < today:
                flags.append((m["id"], f"scheduled date {sd} has passed; record the result"))
        if status == "studying":
            td = parse_date(m.get("target_date"))
            if td and td < today:
                flags.append((m["id"], f"target date {td} has passed; move the date or pause"))
    return flags


def next_milestone(state, catalog):
    """In-progress work first; otherwise the first required, unblocked cert in phase order."""
    certs = certs_by_id(catalog)
    by_id = {m["id"]: m for m in state["milestones"]}
    for want in ("scheduled", "studying"):
        for m in state["milestones"]:
            if m["status"] == want:
                return m, f"already {want}"
    for phase in catalog["phases"]:
        for cid in phase["cert_ids"]:
            m = by_id.get(cid)
            cert = certs[cid]
            if not m or m["status"] in ("passed",) or cert.get("optional") or phase.get("optional"):
                continue
            ok, why = prereqs_met(cert, state)
            if ok:
                return m, f"first open item in {phase['id']} {phase['name']}"
    return None, "every required milestone is passed or optional"


# ---- CLI -------------------------------------------------------------------

def _line(m):
    extra = []
    if m.get("target_date"):
        extra.append(f"target {m['target_date']}")
    if m.get("scheduled_date") and m["status"] == "scheduled":
        extra.append(f"exam {m['scheduled_date']}")
    if m.get("expires_date") and m["status"] == "passed":
        extra.append(f"expires {m['expires_date']}")
    if m.get("credential_level") and m["status"] == "passed" and m["credential_level"] != "full":
        extra.append(m["credential_level"])
    tail = ("  [" + "; ".join(extra) + "]") if extra else ""
    return f"{m['status']:<12} {m['id']:<28} {m['name']}{tail}"


def build_parser():
    p = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    p.add_argument("--file", help="tracker JSON path (default tracker/milestones.json)")
    p.add_argument("--catalog", help="catalog JSON path")
    p.add_argument("--today", help="override today's date, YYYY-MM-DD (for tests)")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("init", help="add any missing milestones from the catalog")
    ls = sub.add_parser("list", help="list milestones")
    ls.add_argument("--status", choices=STATUSES)
    sh = sub.add_parser("show", help="show one milestone and its catalog facts")
    sh.add_argument("id")
    sub.add_parser("next", help="show the next milestone to work on")
    up = sub.add_parser("update", help="update status or fields")
    up.add_argument("id")
    up.add_argument("--status", choices=STATUSES)
    up.add_argument("--target-date")
    up.add_argument("--scheduled-date")
    up.add_argument("--approval-quote", help="Ymairis's own words approving the exam booking")
    up.add_argument("--passed-date")
    up.add_argument("--credential-level", choices=CREDENTIAL_LEVELS)
    up.add_argument("--cpe-earned", type=float)
    up.add_argument("--external-prereq", help="a prerequisite credential held outside this tracker")
    up.add_argument("--note")
    rn = sub.add_parser("renew", help="record a renewal of a passed, full credential")
    rn.add_argument("id")
    rn.add_argument("--date")
    rf = sub.add_parser("renewals", help="flag renewals, CPE gaps and missed dates")
    rf.add_argument("--within-days", type=int, default=180)
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    today = parse_date(args.today) if args.today else date.today()
    catalog = load_catalog(args.catalog)
    state = load_state(args.file)
    try:
        if args.cmd == "init":
            added = init_state(state, catalog)
            save_state(state, args.file)
            print(f"added {len(added)} milestone(s)" + (": " + ", ".join(added) if added else ""))
        elif args.cmd == "list":
            rows = [m for m in state["milestones"] if not args.status or m["status"] == args.status]
            for m in rows:
                print(_line(m))
            if not rows:
                print("no milestones match")
        elif args.cmd == "show":
            m = find(state, args.id)
            cert = certs_by_id(catalog)[args.id]
            print(json.dumps(m, indent=2))
            print("\ncatalog:", cert["prerequisites"])
            print("cost:", cert["cost_notes"])
            for s in cert["sources"]:
                print(f"  source ({s['tier']}, read {s['read_on']}): {s['url']}")
        elif args.cmd == "next":
            m, why = next_milestone(state, catalog)
            print(_line(m) + f"\n  why: {why}" if m else why)
        elif args.cmd == "update":
            m = apply_update(state, catalog, args.id, today, status=args.status, target_date=args.target_date,
                             scheduled_date=args.scheduled_date, approval_quote=args.approval_quote,
                             passed_date=args.passed_date, credential_level=args.credential_level,
                             cpe_earned=args.cpe_earned, external_prereq=args.external_prereq, note=args.note)
            save_state(state, args.file)
            print(_line(m))
        elif args.cmd == "renew":
            m = apply_renew(state, catalog, args.id, today, args.date)
            save_state(state, args.file)
            print(_line(m))
        elif args.cmd == "renewals":
            flags = renewal_flags(state, today, args.within_days)
            for cid, text in flags:
                print(f"{cid}: {text}")
            if not flags:
                print("nothing needs attention")
    except TrackerError as err:
        print(f"error: {err}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
