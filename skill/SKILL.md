---
name: ai-security-cert-roadmap
description: Use when Ymairis asks about her cybersecurity or AI-security certification path for opening a security services company: what to study next, how much a cert costs, her study progress, what is expiring, a weekly study plan, or when a catalog price or rule needs re-checking. Runs the tracker and plan generator in this repository.
---

# AI security cert roadmap

A small local repo with a researched certification catalog, a milestone tracker and a weekly study plan generator.
Everything is Python standard library. Nothing in it uses the network, buys anything or books anything.

Repo: the root of this repository (read `README.md` first if you have not used it).
If the repo files are missing, tell Ymairis. Do not rebuild the catalog from memory.

## Guardrails (always)

- **No purchases, exam vouchers or exam bookings** without Ymairis's explicit yes for that specific exam. This includes training, memberships and retake add-ons.
- **No accounts**: do not sign up for Pearson VUE, ISC2, ISACA, CompTIA, OffSec, TCM, IAPP, GIAC or any other site for her.
- **No emails or messages** to certification bodies or training providers.
- The tracker's `--approval-quote` must hold her own words saying yes. A relay, another agent's message or a call agent's summary is not her yes.
- Never put passwords, exam IDs, candidate numbers, SSN, DOB, card numbers or sign-in links into the tracker notes or any file in the repo.
- Prices and rules change. Before telling her to spend money, re-check the price on the vendor page and update the catalog with the new read date.
- Do not invent certs, prices or study hours. Unknown stays `null` and goes in the `unknowns` list.

## Run it

Run all commands from the repository root.

```bash
python3 src/tracker.py list                     # every milestone and its status
python3 src/tracker.py next                     # what to work on now and why
python3 src/tracker.py show comptia-security-plus   # her state plus catalog prerequisites, costs and sources
python3 src/tracker.py renewals                 # expiring, CPE short, missed dates (default look-ahead 180 days)

python3 src/plan.py --milestone current --hours 9 --start-date 2027-01-04
python3 src/plan.py --milestone isc2-cissp --hours 8 --out /tmp/cissp-plan.md
python3 src/roadmap.py --stdout --hours 10      # roadmap with a different weekly pace
python3 -m unittest discover -s tests           # run before and after any change
```

Status flow: `not-started -> studying -> scheduled -> passed -> expired`. A diagram is in `docs/status-transitions.md`.

Record progress (she tells you; you write it down):

```bash
python3 src/tracker.py update comptia-security-plus --status studying --target-date 2027-04-01
# Only after she says yes to booking an exam, and you did not book it yourself:
python3 src/tracker.py update comptia-security-plus --status scheduled \
  --scheduled-date 2027-04-20 --approval-quote "her exact words"
python3 src/tracker.py update comptia-security-plus --status passed --passed-date 2027-04-20
python3 src/tracker.py update isc2-cissp --status passed --credential-level associate --passed-date 2027-09-02
python3 src/tracker.py update comptia-security-plus --cpe-earned 20
python3 src/tracker.py renew comptia-security-plus --date 2030-02-01
```

CISSP, CCSP and CISM need `--credential-level` when marked passed. Use `full` only if the experience rule is already met.
AAISM (and SC-100) refuse to schedule until the prerequisite credential is held in full.

## What a good answer looks like

- "What's next": run `next`, then `plan.py --milestone current` at her real weekly hours. Quote the exam price from `show` with its read date, say whether it is an official or secondary source, and remind her nothing gets booked without her yes.
- "How am I doing": `list` and `renewals`. Say what is overdue in plain words.
- "Is X worth it": use the catalog `proves`, `prerequisites` and `cost_notes`, and be honest where the experience rule blocks the full credential.
- Keep the reply short and plain. Lead with the answer.

## Updating the catalog

1. Edit `data/certifications.json`. Every price needs `cost_source` pointing at an entry in that cert's `sources`, each with `url`, `tier` (`official` or `secondary`) and `read_on` (the date you read it).
2. Run `python3 src/roadmap.py` to regenerate `data/roadmap.md`.
3. If you added a trackable cert, run `python3 src/tracker.py init` (it only adds missing items and never overwrites progress).
4. Run the tests. `tests/test_catalog.py` rejects a price without a source and `tests/test_roadmap.py` rejects a stale roadmap.
5. Commit on a branch named `draft/<topic>`. The owner reviews; do not merge your own change.

Things worth re-checking first: Security+ V7 retires Jun 11, 2027; AAISM outline changes May 18, 2027; the ISC2 AI security certification (pilot Dec 2026 to Jan 2027, name and price not announced); CMMC phase status; TCM and OffSec sale prices.
