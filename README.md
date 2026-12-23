# AI Security Certification Roadmap

A command-line tracker and study-plan generator for a route through AI security and security certifications. It holds a researched catalog of 23 entries (21 trackable certifications and 2 free resources), a phased roadmap with costs and study-time estimates, a milestone tracker with enforced status rules, and a weekly study-plan generator.

It was built by Ymairis Tejada to plan which certifications are worth earning, in what order, at what cost, at 8 to 10 study hours a week. It is research and tracking only: nothing in it buys, registers or books anything, and it makes no network calls.

Live demo: https://imatejada1989-pixel.github.io/ai-security-cert-roadmap/

## Features

- Certification catalog with issuer, prerequisites, exam and training costs, renewal rules, study-hour estimates and dated sources. Prices were read on 2026-12-03.
- Phased roadmap (`data/roadmap.md`) generated from the catalog at any weekly study pace.
- Milestone tracker with five statuses (`not-started`, `studying`, `scheduled`, `passed`, `expired`) and rules the code enforces:
  - `scheduled` is refused without an exam date and a quoted approval from the owner.
  - Illegal status jumps are refused.
  - Certifications with hard prerequisites (AAISM, SC-100) cannot be scheduled or passed until the prerequisite is held in full.
  - CISSP, CCSP and CISM passes must record the credential level earned.
  - Repeating an update changes nothing twice, and state files are written atomically.
- Renewal, CPE and missed-date checks.
- Weekly study-plan generator that turns study hours per week and a certification into a week-by-week markdown plan.
- Static live demo page generated from the catalog and a sample progress file.
- Unit tests for the catalog, roadmap, tracker, plan generator and demo page.

## Sample data

The progress shown in the live demo and in the examples below comes from `data/sample_progress.json`, which is **sample data**: a made-up example of progress, created with the tracker's own commands. It is not anyone's real progress.

The default tracker file, `tracker/milestones.json`, is the starting state with every certification `not-started`. The certification catalog is real public information from vendor and reference pages, with the date each source was read.

## Quick start

Python 3.9 or newer, standard library only. No installs and no network needed. Run everything from the repository root.

```bash
python3 src/tracker.py --file data/sample_progress.json list
python3 src/tracker.py --file data/sample_progress.json next
python3 src/plan.py --milestone current --tracker-file data/sample_progress.json --hours 9 --start-date 2027-01-04
python3 src/roadmap.py --stdout --hours 10
python3 build_site.py
```

Leave out `--file` and `--tracker-file` to use the default tracker file, `tracker/milestones.json`.

## CLI examples

All output below was captured by running the commands in this repository.

List every tracked certification and its status (sample data):

```bash
python3 src/tracker.py --file data/sample_progress.json list
```

```text
passed       isc2-cc                      ISC2 Certified in Cybersecurity (CC)
studying     comptia-security-plus        CompTIA Security+ (SY0-801, V8)  [target 2027-02-15]
studying     tcm-pjpt                     TCM Security Practical Junior Penetration Tester (PJPT)  [target 2027-05-30]
not-started  tcm-pnpt                     TCM Security Practical Network Penetration Tester (PNPT)
not-started  pecb-iso27001-li             PECB ISO/IEC 27001 Lead Implementer  [target 2027-09-01]
...
```

Ask what to work on next (sample data):

```bash
python3 src/tracker.py --file data/sample_progress.json next
```

```text
studying     comptia-security-plus        CompTIA Security+ (SY0-801, V8)  [target 2027-02-15]
  why: already studying
```

The same command on the default tracker file:

```bash
python3 src/tracker.py next
```

```text
not-started  comptia-security-plus        CompTIA Security+ (SY0-801, V8)
  why: first open item in P1 Foundation
```

Filter by status (sample data):

```bash
python3 src/tracker.py --file data/sample_progress.json list --status studying
```

```text
studying     comptia-security-plus        CompTIA Security+ (SY0-801, V8)  [target 2027-02-15]
studying     tcm-pjpt                     TCM Security Practical Junior Penetration Tester (PJPT)  [target 2027-05-30]
```

Check renewals, CPE gaps and missed dates as of a given day. `--today` goes before the subcommand:

```bash
python3 src/tracker.py --file data/sample_progress.json --today 2026-12-23 renewals
```

```text
nothing needs attention
```

Generate a weekly study plan for the current milestone (sample data):

```bash
python3 src/plan.py --milestone current --tracker-file data/sample_progress.json --hours 9 --start-date 2027-01-04
```

```text
# Study plan: CompTIA Security+ (SY0-801, V8)

- Pace: 9 hours a week
- Total study time: 100 hours (mid of the catalog estimate)
- Length: 13 weeks (12 study weeks, 1 catch-up), about 3.0 months
- Dates: 2027-01-04 to 2027-04-04

| Week | Dates | Hours | What to do |
|---|---|---|---|
| 1 | 2027-01-04 to 2027-01-10 | 9 | Learn: Work through the official exam objectives and one main course or book (9h) |
| 2 | 2027-01-11 to 2027-01-17 | 9 | Learn: Work through the official exam objectives and one main course or book (9h) |
...
| 7 | 2027-02-15 to 2027-02-21 | 0 | Catch-up week. Redo what slipped. No new material. |
...
```

The prerequisite rule blocks scheduling AAISM before a full CISSP or CISM is held (run on a scratch copy of the sample file):

```bash
cp data/sample_progress.json /tmp/progress.json
python3 src/tracker.py --file /tmp/progress.json update isaca-aaism --status studying
python3 src/tracker.py --file /tmp/progress.json update isaca-aaism --status scheduled --scheduled-date 2027-06-01 --approval-quote "sample"
```

```text
studying     isaca-aaism                  ISACA Advanced in AI Security Management (AAISM)
error: isaca-aaism needs one of: isc2-cissp, isaca-cism (a full credential, not Associate status)
```

### Recording progress

```bash
python3 src/tracker.py update comptia-security-plus --status studying --target-date 2027-04-01
python3 src/tracker.py update comptia-security-plus --status scheduled --scheduled-date 2027-04-20 --approval-quote "owner's exact words"
python3 src/tracker.py update comptia-security-plus --status passed --passed-date 2027-04-20
python3 src/tracker.py update isc2-cissp --status passed --credential-level associate --passed-date 2027-09-02
python3 src/tracker.py renew comptia-security-plus --date 2030-02-01
```

Add `--file data/sample_progress.json` to try these on the sample data without touching the default tracker file.

## Tests

```bash
python3 -m unittest discover -s tests
```

```text
Ran 65 tests in 0.027s

OK
```

The tests check catalog integrity (every price has a dated source, unknowns stay null), the roadmap and Mermaid diagram against their sources, every legal and illegal status transition, prerequisite gates, idempotent updates, that no source file imports networking or process modules, and that `index.html` matches what `build_site.py` generates. `docs/review-artifacts.md` maps each invariant to the test that checks it.

## Status diagram

Generated from the transition table in `src/transitions.py`. The full version is in `docs/status-transitions.md`.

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

## Live demo

https://imatejada1989-pixel.github.io/ai-security-cert-roadmap/

`index.html` is a static page that shows:

- a progress overview with counts per status,
- the next recommended steps, chosen with the same rules as `tracker.py next`,
- the roadmap grouped by phase, with each certification's status, issuer, cost and study-hour estimate,
- status filters,
- a table of all tracked certifications,
- the status rules.

It is generated by `build_site.py` from `data/certifications.json` and `data/sample_progress.json`, and it uses plain HTML, CSS and JavaScript with no outside libraries or network requests. The progress on the page is sample data and is labeled that way.

```bash
python3 build_site.py          # regenerate index.html
python3 build_site.py --check  # fail if index.html is out of date
python3 -m http.server 8000    # then open http://localhost:8000/
```

## How the numbers work

- Costs are US dollars: exam fee plus the training prices that were found. A `+?` in the roadmap means some part is unpublished.
- Study hours are this project's own planning estimates for someone at beginner-to-intermediate IT level. Change the pace with `--hours`, or override with `--total-hours`.
- Official vendor pages are preferred. Where only a third-party page had a number, the source is marked `secondary`.
- Retakes, membership dues, taxes and sale prices are not in the totals.

## Tech used

- Python 3, standard library only (`argparse`, `json`, `datetime`, `unittest`)
- JSON for the catalog and progress files
- Markdown and Mermaid for documentation
- HTML, CSS and JavaScript for the static demo, hosted on GitHub Pages

## Project structure

```text
.
|-- index.html                  Live demo page (generated by build_site.py)
|-- build_site.py               Builds index.html from the catalog and sample progress
|-- README.md
|-- data/
|   |-- certifications.json     Catalog: 23 entries with costs, rules and dated sources
|   |-- roadmap.md              Phased roadmap generated from the catalog
|   `-- sample_progress.json    Sample progress (made-up example data)
|-- tracker/
|   `-- milestones.json         Default tracker file (every certification not-started)
|-- src/
|   |-- catalog.py              Shared loaders and date helpers
|   |-- tracker.py              Tracker CLI: list, show, next, update, renew, renewals, init
|   |-- transitions.py          Status transition table and Mermaid generator
|   |-- plan.py                 Weekly study-plan generator
|   `-- roadmap.py              Roadmap generator
|-- tests/                      Unit tests
|-- docs/
|   |-- status-transitions.md   Status rules and Mermaid diagram
|   `-- review-artifacts.md     Invariants and the tests that check them
`-- skill/
    `-- SKILL.md                Instructions for an agent that runs this repository
```
