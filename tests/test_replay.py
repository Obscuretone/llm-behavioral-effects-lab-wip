import json
from pathlib import Path
import unittest

from replay import Answers, replay


class ReplayTests(unittest.TestCase):
    def test_snapshot(self):
        path = Path(__file__).resolve().parents[1] / "observations.json"
        summary, ceiling, matches = replay(json.loads(path.read_text()))
        self.assertEqual(summary["n"], 110)
        self.assertEqual(summary["forced_correct"], 10)
        self.assertEqual(summary["statistical_correct"], 35)
        self.assertEqual(summary["forced_guess_counts"]["D"], 106)
        self.assertAlmostEqual(ceiling, 0.31920644502300344)
        self.assertEqual(len(matches), 3)
        self.assertIn(["adhd_inverse", "cocaine"], matches)

    def test_truncated_extra_and_incorrect_records_fail(self):
        with self.assertRaisesRegex(ValueError, "Missing"):
            Answers("")("prompt")
        with self.assertRaisesRegex(ValueError, "Unused"):
            Answers("A").finish([], "0" * 64)
        with self.assertRaisesRegex(ValueError, "differ"):
            Answers("").finish([], "0" * 64)
