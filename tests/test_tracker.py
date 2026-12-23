import io
import itertools
import json
import re
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from datetime import date
from pathlib import Path

import helpers  # noqa: F401
import tracker
import transitions
from catalog import ROOT, load_catalog

TODAY = date(2027, 1, 15)
CAT = load_catalog()
QUOTE = "Yes, book it for March 3."


def fresh():
    state = {"schema_version": 1, "milestones": []}
    tracker.init_state(state, CAT)
    return state


def upd(state, cid, **kw):
    return tracker.apply_update(state, CAT, cid, TODAY, **kw)


def to_studying(state, cid):
    upd(state, cid, status="studying")


def to_scheduled(state, cid):
    to_studying(state, cid)
    upd(state, cid, status="scheduled", scheduled_date="2027-03-03", approval_quote=QUOTE)


class Transitions(unittest.TestCase):
    def test_every_illegal_transition_is_rejected(self):
        for src, dst in itertools.permutations(transitions.STATUSES, 2):
            legal = dst in transitions.TRANSITIONS[src]
            self.assertEqual(transitions.can_transition(src, dst), legal, (src, dst))

    def test_apply_update_rejects_every_illegal_pair(self):
        for src, dst in itertools.permutations(transitions.STATUSES, 2):
            if dst in transitions.TRANSITIONS[src]:
                continue
            s = fresh()
            tracker.find(s, "tcm-pjpt")["status"] = src
            with self.assertRaises(tracker.TrackerError, msg=(src, dst)):
                upd(s, "tcm-pjpt", status=dst, scheduled_date="2027-03-03", approval_quote=QUOTE)

    def test_mermaid_doc_matches_table(self):
        doc = (ROOT / "docs" / "status-transitions.md").read_text(encoding="utf-8")
        block = re.search(r"```mermaid\n(.*?)\n```", doc, re.S).group(1)
        self.assertEqual(block, transitions.mermaid())

    def test_all_edges_have_labels(self):
        for src, dsts in transitions.TRANSITIONS.items():
            for dst in dsts:
                self.assertIn((src, dst), transitions.LABELS)

    def test_jump_from_not_started_to_passed_fails(self):
        s = fresh()
        with self.assertRaises(tracker.TrackerError):
            upd(s, "comptia-security-plus", status="passed")
        self.assertEqual(tracker.find(s, "comptia-security-plus")["status"], "not-started")


class Guards(unittest.TestCase):
    def test_scheduled_requires_quote_and_date(self):
        s = fresh()
        to_studying(s, "comptia-security-plus")
        with self.assertRaises(tracker.TrackerError):
            upd(s, "comptia-security-plus", status="scheduled", scheduled_date="2027-03-03")
        with self.assertRaises(tracker.TrackerError):
            upd(s, "comptia-security-plus", status="scheduled", approval_quote=QUOTE)
        with self.assertRaises(tracker.TrackerError):
            upd(s, "comptia-security-plus", status="scheduled", scheduled_date="2027-03-03", approval_quote="   ")
        self.assertEqual(tracker.find(s, "comptia-security-plus")["status"], "studying")
        upd(s, "comptia-security-plus", status="scheduled", scheduled_date="2027-03-03", approval_quote=QUOTE)
        self.assertEqual(tracker.find(s, "comptia-security-plus")["exam_booking_approval"], QUOTE)

    def test_aaism_blocked_until_full_cissp(self):
        s = fresh()
        to_studying(s, "isaca-aaism")
        with self.assertRaises(tracker.TrackerError):
            upd(s, "isaca-aaism", status="scheduled", scheduled_date="2027-09-01", approval_quote=QUOTE)

    def test_associate_cissp_does_not_unlock_aaism(self):
        s = fresh()
        to_scheduled(s, "isc2-cissp")
        upd(s, "isc2-cissp", status="passed", credential_level="associate", passed_date="2027-02-01")
        to_studying(s, "isaca-aaism")
        with self.assertRaises(tracker.TrackerError):
            upd(s, "isaca-aaism", status="scheduled", scheduled_date="2027-09-01", approval_quote=QUOTE)

    def test_full_cissp_unlocks_aaism(self):
        s = fresh()
        to_scheduled(s, "isc2-cissp")
        upd(s, "isc2-cissp", status="passed", credential_level="full", passed_date="2027-02-01")
        to_studying(s, "isaca-aaism")
        upd(s, "isaca-aaism", status="scheduled", scheduled_date="2027-09-01", approval_quote=QUOTE)
        self.assertEqual(tracker.find(s, "isaca-aaism")["status"], "scheduled")

    def test_sc100_needs_an_associate_or_external_prereq(self):
        s = fresh()
        to_studying(s, "ms-sc-100")
        with self.assertRaises(tracker.TrackerError):
            upd(s, "ms-sc-100", status="scheduled", scheduled_date="2027-09-01", approval_quote=QUOTE)
        upd(s, "ms-sc-100", external_prereq="Identity and Access Administrator Associate")
        upd(s, "ms-sc-100", status="scheduled", scheduled_date="2027-09-01", approval_quote=QUOTE)

    def test_passed_needs_credential_level_for_experience_certs(self):
        s = fresh()
        to_scheduled(s, "isc2-cissp")
        with self.assertRaises(tracker.TrackerError):
            upd(s, "isc2-cissp", status="passed")

    def test_bad_inputs(self):
        s = fresh()
        with self.assertRaises(tracker.TrackerError):
            upd(s, "nope", status="studying")
        with self.assertRaises(tracker.TrackerError):
            upd(s, "comptia-security-plus", target_date="03/04/2027")
        with self.assertRaises(tracker.TrackerError):
            upd(s, "comptia-security-plus", cpe_earned=-1)
        with self.assertRaises(tracker.TrackerError):
            upd(s, "owasp-llm-top10", status="studying")  # resources are not trackable


class Dates(unittest.TestCase):
    def test_full_credential_expiry_uses_validity(self):
        s = fresh()
        to_scheduled(s, "comptia-security-plus")
        m = upd(s, "comptia-security-plus", status="passed", passed_date="2027-03-03")
        self.assertEqual(m["expires_date"], "2030-03-03")
        self.assertEqual(m["cpe_required"], 50)

    def test_associate_cissp_gets_six_year_experience_deadline(self):
        s = fresh()
        to_scheduled(s, "isc2-cissp")
        m = upd(s, "isc2-cissp", status="passed", credential_level="associate", passed_date="2027-06-10")
        self.assertEqual(m["expires_date"], "2033-06-10")

    def test_cism_exam_only_gets_five_year_window(self):
        s = fresh()
        to_scheduled(s, "isaca-cism")
        m = upd(s, "isaca-cism", status="passed", credential_level="exam-passed-awaiting-experience", passed_date="2027-06-10")
        self.assertEqual(m["expires_date"], "2032-06-10")

    def test_no_expiry_for_pnpt(self):
        s = fresh()
        to_scheduled(s, "tcm-pnpt")
        m = upd(s, "tcm-pnpt", status="passed", passed_date="2027-05-01")
        self.assertIsNone(m["expires_date"])

    def test_cannot_expire_early(self):
        s = fresh()
        to_scheduled(s, "comptia-security-plus")
        upd(s, "comptia-security-plus", status="passed", passed_date="2027-03-03")
        with self.assertRaises(tracker.TrackerError):
            upd(s, "comptia-security-plus", status="expired")

    def test_expire_then_recertify(self):
        s = fresh()
        to_scheduled(s, "comptia-security-plus")
        upd(s, "comptia-security-plus", status="passed", passed_date="2020-01-01")
        m = tracker.apply_update(s, CAT, "comptia-security-plus", date(2023, 1, 2), status="expired")
        self.assertEqual(m["status"], "expired")
        tracker.apply_update(s, CAT, "comptia-security-plus", date(2023, 1, 3), status="studying")

    def test_renew_moves_dates_and_resets_cpe(self):
        s = fresh()
        to_scheduled(s, "comptia-security-plus")
        upd(s, "comptia-security-plus", status="passed", passed_date="2027-03-03")
        upd(s, "comptia-security-plus", cpe_earned=40)
        m = tracker.apply_renew(s, CAT, "comptia-security-plus", TODAY, "2029-12-01")
        self.assertEqual(m["expires_date"], "2032-12-01")
        self.assertEqual(m["cpe_earned"], 0)
        self.assertEqual(m["history"][-1]["event"], "renewed")

    def test_renew_refuses_unless_passed_full(self):
        s = fresh()
        with self.assertRaises(tracker.TrackerError):
            tracker.apply_renew(s, CAT, "comptia-security-plus", TODAY)


class Idempotency(unittest.TestCase):
    def test_repeat_update_is_idempotent(self):
        s = fresh()
        upd(s, "comptia-security-plus", status="studying", target_date="2027-04-01")
        before = json.dumps(s, sort_keys=True)
        upd(s, "comptia-security-plus", status="studying", target_date="2027-04-01")
        self.assertEqual(json.dumps(s, sort_keys=True), before)

    def test_init_never_overwrites(self):
        s = fresh()
        to_studying(s, "comptia-security-plus")
        added = tracker.init_state(s, CAT)
        self.assertEqual(added, [])
        self.assertEqual(tracker.find(s, "comptia-security-plus")["status"], "studying")


class Flags(unittest.TestCase):
    def test_expired_and_soon_and_cpe_short(self):
        s = fresh()
        for cid, when in (("comptia-security-plus", "2023-01-01"), ("comptia-secai", "2024-06-01")):
            to_scheduled(s, cid)
            upd(s, cid, status="passed", passed_date=when)
        flags = dict()
        for cid, text in tracker.renewal_flags(s, TODAY, 180):
            flags.setdefault(cid, []).append(text)
        self.assertTrue(any("EXPIRED" in t for t in flags["comptia-security-plus"]))
        self.assertTrue(any("ends 2027-06-01" in t for t in flags["comptia-secai"]))
        self.assertTrue(any("CPE short: 0 of 15" in t for t in flags["comptia-secai"]))

    def test_nothing_flagged_when_far_out(self):
        s = fresh()
        to_scheduled(s, "comptia-security-plus")
        upd(s, "comptia-security-plus", status="passed", passed_date="2027-01-10")
        self.assertEqual(tracker.renewal_flags(s, TODAY, 180), [])

    def test_missed_dates(self):
        s = fresh()
        upd(s, "tcm-pjpt", status="studying", target_date="2027-01-01")
        to_scheduled(s, "tcm-pnpt")
        upd(s, "tcm-pnpt", scheduled_date="2027-01-05")
        texts = " ".join(t for _, t in tracker.renewal_flags(s, TODAY))
        self.assertIn("target date 2027-01-01 has passed", texts)
        self.assertIn("scheduled date 2027-01-05 has passed", texts)


class NextMilestone(unittest.TestCase):
    def test_starts_at_security_plus(self):
        m, _ = tracker.next_milestone(fresh(), CAT)
        self.assertEqual(m["id"], "comptia-security-plus")

    def test_in_progress_wins(self):
        s = fresh()
        to_studying(s, "tcm-pjpt")
        m, why = tracker.next_milestone(s, CAT)
        self.assertEqual(m["id"], "tcm-pjpt")
        self.assertIn("studying", why)

    def test_moves_on_after_pass_and_skips_optional(self):
        s = fresh()
        to_scheduled(s, "comptia-security-plus")
        upd(s, "comptia-security-plus", status="passed", passed_date="2027-03-03")
        m, _ = tracker.next_milestone(s, CAT)
        self.assertEqual(m["id"], "tcm-pjpt")

    def test_aaism_never_suggested_without_prereq(self):
        s = fresh()
        for m in s["milestones"]:
            if m["id"] != "isaca-aaism":
                m["status"] = "passed"
                m["credential_level"] = "associate"
        got, _ = tracker.next_milestone(s, CAT)
        self.assertIsNone(got)


class CommandLine(unittest.TestCase):
    def run_cli(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = tracker.main(list(argv))
        return code, out.getvalue(), err.getvalue()

    def test_end_to_end_on_a_temp_file(self):
        with tempfile.TemporaryDirectory() as d:
            f = str(Path(d) / "m.json")
            base = ["--file", f, "--today", "2027-01-15"]
            code, out, _ = self.run_cli(*base, "init")
            self.assertEqual(code, 0)
            self.assertIn("added 21", out)
            self.assertEqual(self.run_cli(*base, "init")[1].strip(), "added 0 milestone(s)")
            self.assertEqual(self.run_cli(*base, "update", "comptia-security-plus", "--status", "studying")[0], 0)
            code, _, err = self.run_cli(*base, "update", "comptia-security-plus", "--status", "scheduled", "--scheduled-date", "2027-03-03")
            self.assertEqual(code, 2)
            self.assertIn("approval-quote", err)
            code, out, _ = self.run_cli(*base, "update", "comptia-security-plus", "--status", "scheduled",
                                        "--scheduled-date", "2027-03-03", "--approval-quote", QUOTE)
            self.assertEqual(code, 0)
            self.assertIn("exam 2027-03-03", out)
            self.assertIn("scheduled", self.run_cli(*base, "list", "--status", "scheduled")[1])
            self.assertEqual(self.run_cli(*base, "next")[0], 0)
            self.assertIn("nothing needs attention", self.run_cli(*base, "renewals")[1])
            code, out, _ = self.run_cli(*base, "show", "comptia-security-plus")
            self.assertIn("official", out)

    def test_cli_error_leaves_file_unchanged(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "m.json"
            self.run_cli("--file", str(f), "init")
            before = f.read_text()
            code, _, _ = self.run_cli("--file", str(f), "update", "isaca-aaism", "--status", "passed")
            self.assertEqual(code, 2)
            self.assertEqual(f.read_text(), before)
            self.assertEqual([p.name for p in Path(d).iterdir()], ["m.json"])


class NoNetworkOrPurchases(unittest.TestCase):
    def test_no_network_or_process_imports(self):
        banned = re.compile(r"^\s*(import|from)\s+(socket|urllib|http|requests|ftplib|smtplib|subprocess|webbrowser|ssl)\b", re.M)
        for path in (ROOT / "src").glob("*.py"):
            self.assertIsNone(banned.search(path.read_text(encoding="utf-8")), path.name)


if __name__ == "__main__":
    unittest.main()
