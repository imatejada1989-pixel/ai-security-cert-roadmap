# Milestone status transitions

Every certification in `tracker/milestones.json` is in exactly one of five states. The table in
`src/transitions.py` is the single source of truth. The diagram below is the same table, and
`tests/test_tracker.py` fails if the two ever differ.

```mermaid
stateDiagram-v2
    [*] --> not-started
    not-started --> studying: start studying
    studying --> scheduled: exam booked (needs Ymairis's yes)
    studying --> not-started: paused or deferred
    scheduled --> passed: passed exam
    scheduled --> studying: failed or rescheduled
    passed --> expired: validity or experience window ran out
    expired --> studying: re-certify
    passed --> passed: renew (new dates, CPE reset)
```

## Rules the code enforces

- `studying -> scheduled` records that an exam was booked. It is refused without `--scheduled-date` and
  `--approval-quote`, which must be Ymairis's own words saying yes. The tracker books nothing itself.
- `scheduled` and `passed` are refused when a hard prerequisite is missing (for example AAISM needs a full CISSP or CISM,
  and Associate of ISC2 status does not count).
- `passed` needs `--credential-level` for certs with an experience requirement (CISSP, CCSP, CISM). `full` is only for
  people who already meet the experience rule. Otherwise the level is `associate` or `exam-passed-awaiting-experience`,
  and the expiry date becomes the experience deadline instead of the renewal date.
- `expired` is only allowed once `expires_date` is today or earlier.
- Setting the same status again changes no history, so repeating a command is safe.
- `renew` keeps the status `passed`, moves the dates forward and resets CPE earned to 0.
