import random
import unittest

from behavior_lab.tasks import AXES, make_trial, summarize
from behavior_lab.profiles import BASE_RATES, PROFILES, Observation, apply, rates


class BehaviorTests(unittest.TestCase):
    def test_inversion_reflects_about_the_same_baseline(self):
        for profile, entry in PROFILES.items():
            for axis, baseline in BASE_RATES.items():
                forward = rates(profile)[axis]
                inverse = rates(profile, inverted=True)[axis]
                self.assertAlmostEqual(forward + inverse, 2 * baseline)
                self.assertAlmostEqual(forward - baseline, entry.shifts.get(axis, 0))

    def test_alteration_only_replaces_tagged_observation(self):
        notes = [Observation("Keep this"), Observation("Earlier detail", "retention", "")]
        self.assertEqual(apply(notes, {"retention": 1}, random.Random(0)), ("Keep this",))
        self.assertEqual(
            apply(notes, {"retention": 0}, random.Random(0)), ("Keep this", "Earlier detail")
        )
        with self.assertRaises(ValueError):
            apply(notes, {"retention": 1.1}, random.Random(0))

    def test_trials_keep_options_and_untagged_control(self):
        rng = random.Random(45)
        for axis in AXES:
            for _ in range(12):
                trial = make_trial(axis, rng)
                clean, altered = trial.prompt("clean"), trial.prompt("altered")
                self.assertEqual(clean.splitlines()[-5:], altered.splitlines()[-5:])
                self.assertEqual(clean == altered, axis == "direct_lookup")

    def test_weighted_scoring_uses_both_answers(self):
        rows = [
            {
                "axis": axis,
                "correct": "A",
                "answers": {"clean": "A", "altered": "B", "sham": "A"},
                "prompts": {"clean": "clean", "altered": "altered"},
            }
            for axis in AXES
        ]
        _, effects = summarize(rows, 4)
        cocaine = next(
            row for row in effects if row["profile"] == "cocaine" and row["axis"] == "attention"
        )
        self.assertAlmostEqual(cocaine["baseline"], 0.75)
        self.assertAlmostEqual(cocaine["delta"], 0.20)


if __name__ == "__main__":
    unittest.main()
