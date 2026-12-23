"""Single source of truth for milestone status transitions.

docs/status-transitions.md is generated from this table and a test keeps the two in sync.
"""
STATUSES = ("not-started", "studying", "scheduled", "passed", "expired")

TRANSITIONS = {
    "not-started": ("studying",),
    "studying": ("scheduled", "not-started"),
    "scheduled": ("passed", "studying"),
    "passed": ("expired",),
    "expired": ("studying",),
}

# Why each edge exists, used in the Mermaid labels.
LABELS = {
    ("not-started", "studying"): "start studying",
    ("studying", "scheduled"): "exam booked (needs Ymairis's yes)",
    ("studying", "not-started"): "paused or deferred",
    ("scheduled", "passed"): "passed exam",
    ("scheduled", "studying"): "failed or rescheduled",
    ("passed", "expired"): "validity or experience window ran out",
    ("expired", "studying"): "re-certify",
}

CREDENTIAL_LEVELS = ("full", "associate", "exam-passed-awaiting-experience")


def can_transition(src, dst):
    return dst in TRANSITIONS.get(src, ())


def mermaid():
    lines = ["stateDiagram-v2", "    [*] --> not-started"]
    for src in STATUSES:
        for dst in TRANSITIONS[src]:
            lines.append(f"    {src} --> {dst}: {LABELS[(src, dst)]}")
    lines.append("    passed --> passed: renew (new dates, CPE reset)")
    return "\n".join(lines)
