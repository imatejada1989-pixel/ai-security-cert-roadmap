"""Shared loaders for the certification catalog. Standard library only, no network."""
import calendar
import json
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CATALOG_PATH = ROOT / "data" / "certifications.json"
TRACKER_PATH = ROOT / "tracker" / "milestones.json"


def load_catalog(path=None):
    with open(path or CATALOG_PATH, encoding="utf-8") as fh:
        return json.load(fh)


def certs_by_id(catalog):
    return {c["id"]: c for c in catalog["certifications"]}


def trackable_certs(catalog):
    return [c for c in catalog["certifications"] if c.get("tracker")]


def add_years(d, years):
    """Add whole years to a date; Feb 29 rolls to Feb 28 in non-leap years."""
    year = d.year + years
    day = min(d.day, calendar.monthrange(year, d.month)[1])
    return date(year, d.month, day)


def parse_date(text):
    if text is None:
        return None
    return date.fromisoformat(text)


def mid_hours(cert, mode="mid"):
    sh = cert.get("study_hours")
    if not sh:
        return None
    if mode == "low":
        return sh["low"]
    if mode == "high":
        return sh["high"]
    return (sh["low"] + sh["high"]) / 2
