import random
import unittest

from behavior_lab.tasks import make_trial
from behavior_lab.blind import PROBES, THRESHOLD, decode, split_items
from behavior_lab.profiles import BASE_RATES


class BlindTests(unittest.TestCase):
    def test_split_keeps_repeated_prompts_in_one_partition(self):
        rng = random.Random(22)
        rows = []
        for axis in BASE_RATES:
            for _ in range(12):
                trial = make_trial(axis, rng)
                rows.extend([{"axis": axis, "prompts": {"clean": trial.prompt("clean")}}] * 2)
        train, test = split_items(rows, 14)
        for axis in BASE_RATES:
            training_prompts = {row["prompts"]["clean"] for row in train[axis]}
            testing_prompts = {row["prompts"]["clean"] for row in test[axis]}
            self.assertTrue(training_prompts.isdisjoint(testing_prompts))
            self.assertEqual(len(train[axis]) + len(test[axis]), 24)

    def test_score_only_decoder_expresses_ambiguity(self):
        winner, posterior = decode({"attention": 6}, {
            "case_a": {"attention": 0.5},
            "case_b": {"attention": 0.5},
        })
        self.assertEqual(winner, "case_a")
        self.assertEqual(posterior, 0.5)


    def test_score_only_decoder_accepts_a_distinct_pattern(self):
        winner, posterior = decode({"attention": PROBES, "retention": 0}, {
            "low_attention": {"attention": 0.05, "retention": 0.95},
            "low_retention": {"attention": 0.95, "retention": 0.05},
        })
        self.assertEqual(winner, "low_retention")
        self.assertGreater(posterior, THRESHOLD)


if __name__ == "__main__":
    unittest.main()
