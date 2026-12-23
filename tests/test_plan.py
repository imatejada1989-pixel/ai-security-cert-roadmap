import io
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from datetime import date
from pathlib import Path

import helpers  # noqa: F401
import plan
import tracker
from catalog import certs_by_id, load_catalog

CAT = load_catalog()
CERTS = certs_by_id(CAT)


class Plan(unittest.TestCase):
    def weeks_for(self, cid, hours, **kw):
        total = plan.total_hours_for(CERTS[cid], kw.get("mode", "mid"), kw.get("total"))
        blocks = plan.build_blocks(CERTS[cid], total)
        return total, blocks, plan.schedule(blocks, hours, kw.get("buffer", 6))

    def test_block_hours_add_up_to_total(self):
        for cid, c in CERTS.items():
            if c.get("study_hours"):
                total, blocks, _ = self.weeks_for(cid, 9)
                self.assertAlmostEqual(sum(h for _, _, h in blocks), round(total * 2) / 2, places=6, msg=cid)

    def test_no_week_exceeds_hours_per_week_and_hours_conserved(self):
        for hours in (4, 8.5, 9, 10, 20):
            total, blocks, weeks = self.weeks_for("isc2-cissp", hours)
            for wk in weeks:
                self.assertLessEqual(sum(h for h, _, _ in wk), hours + 1e-9)
            self.assertAlmostEqual(sum(h for wk in weeks for h, _, _ in wk), sum(b[2] for b in blocks), places=6)

    def test_more_hours_means_fewer_weeks(self):
        _, _, slow = self.weeks_for("isc2-cissp", 5)
        _, _, fast = self.weeks_for("isc2-cissp", 15)
        self.assertGreater(len(slow), len(fast))

    def test_buffer_weeks_are_empty_and_never_last(self):
        _, _, weeks = self.weeks_for("isc2-cissp", 9, buffer=4)
        self.assertTrue(any(not w for w in weeks))
        self.assertTrue(weeks[-1])
        _, _, none = self.weeks_for("isc2-cissp", 9, buffer=0)
        self.assertTrue(all(none))

    def test_weights_drive_learn_hours(self):
        blocks = plan.build_blocks(CERTS["comptia-secai"], 100)
        learn = {lb: h for st, lb, h in blocks if st == "Learn"}
        self.assertGreater(learn["Securing AI systems"], learn["Basic AI concepts related to cybersecurity"])
        self.assertAlmostEqual(sum(learn.values()), 60, delta=0.5)

    def test_render_markdown_has_guardrail_and_dates(self):
        text = plan.render(CERTS["comptia-security-plus"], 9, date(2027, 1, 4))
        self.assertIn("ask Ymairis whether to book the exam", text)
        self.assertIn("2027-01-04 to 2027-01-10", text)
        self.assertIn("planning estimate", text)

    def test_render_is_deterministic(self):
        a = plan.render(CERTS["tcm-pjpt"], 9, date(2027, 1, 4))
        b = plan.render(CERTS["tcm-pjpt"], 9, date(2027, 1, 4))
        self.assertEqual(a, b)

    def test_total_hours_override_and_modes(self):
        c = CERTS["comptia-security-plus"]
        self.assertEqual(plan.total_hours_for(c, "low"), 80)
        self.assertEqual(plan.total_hours_for(c, "high"), 120)
        self.assertEqual(plan.total_hours_for(c, "mid", 50), 50)

    def test_validation(self):
        with self.assertRaises(plan.PlanError):
            plan.render(CERTS["isc2-cissp"], 0)
        with self.assertRaises(plan.PlanError):
            plan.render(CERTS["isc2-cissp"], 80)
        with self.assertRaises(plan.PlanError):
            plan.total_hours_for(CERTS["giac-gaips"])  # no estimate on file
        with self.assertRaises(plan.PlanError):
            plan.total_hours_for(CERTS["isc2-cissp"], override=-3)

    def test_cli(self):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            self.assertEqual(plan.main(["--milestone", "comptia-secai", "--hours", "10", "--start-date", "2027-02-01"]), 0)
            self.assertEqual(plan.main(["--milestone", "nope"]), 2)
            self.assertEqual(plan.main(["--milestone", "giac-gaips"]), 2)
            self.assertEqual(plan.main(["--milestone", "giac-gaips", "--total-hours", "60"]), 0)
        self.assertIn("# Study plan: CompTIA SecAI+", out.getvalue())

    def test_current_milestone_uses_tracker(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "m.json"
            state = {"schema_version": 1, "milestones": []}
            tracker.init_state(state, CAT)
            tracker.save_state(state, f)
            tracker.apply_update(state, CAT, "tcm-pjpt", date(2027, 1, 1), status="studying")
            tracker.save_state(state, f)
            out = io.StringIO()
            with redirect_stdout(out):
                self.assertEqual(plan.main(["--milestone", "current", "--tracker-file", str(f)]), 0)
            self.assertIn("PJPT", out.getvalue())

    def test_output_file(self):
        with tempfile.TemporaryDirectory() as d:
            target = Path(d) / "p.md"
            with redirect_stdout(io.StringIO()):
                plan.main(["--milestone", "iapp-aigp", "--out", str(target)])
            self.assertTrue(target.read_text().startswith("# Study plan: IAPP"))


if __name__ == "__main__":
    unittest.main()
