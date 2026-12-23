import json
import unittest
from datetime import date
from urllib.parse import urlparse

import helpers  # noqa: F401
from catalog import add_years, certs_by_id, load_catalog, trackable_certs
from tracker import load_state


class CatalogIntegrity(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cat = load_catalog()
        cls.certs = certs_by_id(cls.cat)

    def test_ids_unique(self):
        ids = [c["id"] for c in self.cat["certifications"]]
        self.assertEqual(len(ids), len(set(ids)))

    def test_every_cert_has_dated_https_sources(self):
        for c in self.cat["certifications"]:
            self.assertTrue(c["sources"], c["id"])
            for s in c["sources"]:
                self.assertEqual(urlparse(s["url"]).scheme, "https", c["id"])
                self.assertIn(s["tier"], ("official", "secondary"), c["id"])
                date.fromisoformat(s["read_on"])

    def test_every_cert_has_at_least_one_official_source_unless_listed(self):
        for c in self.cat["certifications"]:
            tiers = {s["tier"] for s in c["sources"]}
            self.assertIn("official", tiers, f"{c['id']} has no official source")

    def test_a_price_always_points_at_a_source(self):
        for c in self.cat["certifications"]:
            if c.get("exam_usd") is not None:
                idx = c.get("cost_source")
                self.assertIsNotNone(idx, f"{c['id']} has a price but no cost_source")
                self.assertLess(idx, len(c["sources"]), c["id"])
            else:
                self.assertIsNone(c.get("cost_source"), c["id"])

    def test_training_range_is_ordered(self):
        for c in self.cat["certifications"]:
            lo, hi = c.get("training_usd_low"), c.get("training_usd_high")
            if lo is not None and hi is not None:
                self.assertLessEqual(lo, hi, c["id"])

    def test_unknown_price_is_null_not_zero_or_guess(self):
        for cid in ("isc2-ai-security-tbd", "pecb-iso27001-la"):
            self.assertIsNone(self.certs[cid]["exam_usd"])

    def test_study_hours_are_labeled_as_estimates(self):
        for c in self.cat["certifications"]:
            sh = c.get("study_hours")
            if sh:
                self.assertLessEqual(sh["low"], sh["high"], c["id"])
                self.assertIn("estimate", sh["basis"], c["id"])

    def test_topic_weights_sum_to_100_when_all_present(self):
        for c in self.cat["certifications"]:
            w = [t["weight"] for t in c["topics"]]
            if w and all(x is not None for x in w):
                self.assertAlmostEqual(sum(w), 100, places=3, msg=c["id"])

    def test_phases_reference_real_certs_once(self):
        seen = []
        for ph in self.cat["phases"]:
            for cid in ph["cert_ids"]:
                self.assertIn(cid, self.certs)
                self.assertTrue(self.certs[cid]["tracker"])
                seen.append(cid)
        self.assertEqual(len(seen), len(set(seen)))

    def test_hard_prereqs_reference_tracked_certs(self):
        for c in self.cat["certifications"]:
            hp = c.get("hard_prereqs")
            if hp:
                for pid in hp["any_of"]:
                    self.assertIn(pid, self.certs)

    def test_retired_az500_is_not_a_catalog_entry(self):
        for c in self.cat["certifications"]:
            self.assertNotIn("az-500", c["id"])
            self.assertNotIn("(exam az-500)", c["name"].lower())

    def test_committed_tracker_matches_catalog(self):
        state = load_state()
        tracked = {c["id"] for c in trackable_certs(self.cat)}
        self.assertEqual({m["id"] for m in state["milestones"]}, tracked)

    def test_add_years_leap_day(self):
        self.assertEqual(add_years(date(2028, 2, 29), 3), date(2031, 2, 28))


if __name__ == "__main__":
    unittest.main()
