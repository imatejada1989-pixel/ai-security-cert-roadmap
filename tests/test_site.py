import json
import re
import unittest

import helpers  # noqa: F401
from helpers import ROOT

import sys
sys.path.insert(0, str(ROOT))
import build_site  # noqa: E402


class LiveDemo(unittest.TestCase):
    def test_index_is_generated_from_current_data(self):
        self.assertEqual((ROOT / "index.html").read_text(encoding="utf-8"), build_site.build())

    def test_sample_progress_is_labeled_and_matches_catalog(self):
        sample = json.loads(build_site.SAMPLE_PROGRESS.read_text(encoding="utf-8"))
        self.assertIs(sample["sample_data"], True)
        real = json.loads((ROOT / "tracker" / "milestones.json").read_text(encoding="utf-8"))
        self.assertEqual({m["id"] for m in sample["milestones"]}, {m["id"] for m in real["milestones"]})

    def test_page_labels_sample_data_and_has_no_external_assets(self):
        page = (ROOT / "index.html").read_text(encoding="utf-8")
        self.assertIn("Sample data.", page)
        self.assertIsNone(re.search(r"<(script|link|img)[^>]+(src|href)=[\"']https?://", page))


if __name__ == "__main__":
    unittest.main()
