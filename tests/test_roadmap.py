import unittest

import helpers  # noqa: F401
import roadmap
from catalog import ROOT, certs_by_id, load_catalog

CAT = load_catalog()


class Roadmap(unittest.TestCase):
    def test_roadmap_file_is_current(self):
        committed = (ROOT / "data" / "roadmap.md").read_text(encoding="utf-8")
        self.assertEqual(committed, roadmap.build(CAT, roadmap.DEFAULT_HOURS),
                         "data/roadmap.md is stale; run: python3 src/roadmap.py")

    def test_costs_known_example(self):
        # Security+: $439 exam + $149..$599 training
        lo, hi, unk = roadmap.cert_costs(certs_by_id(CAT)["comptia-security-plus"])
        self.assertEqual((lo, hi, unk), (588, 1038, False))

    def test_unknown_training_flags_the_row(self):
        lo, hi, unk = roadmap.cert_costs(certs_by_id(CAT)["ms-sc-500"])
        self.assertEqual((lo, hi), (165, 165))
        self.assertTrue(unk)

    def test_more_hours_per_week_shortens_months(self):
        c = certs_by_id(CAT)["isc2-cissp"]
        self.assertGreater(roadmap.cert_months(c, 5), roadmap.cert_months(c, 10))

    def test_roadmap_mentions_every_gate_and_the_unknowns(self):
        text = roadmap.build(CAT)
        self.assertIn("ISACA Advanced in AI Security Management (AAISM)** needs one of: isc2-cissp, isaca-cism", text)
        self.assertIn("## Unknowns", text)
        self.assertIn("ISC2 AI security certification (name not announced): Price", text)


if __name__ == "__main__":
    unittest.main()
