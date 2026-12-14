from fractions import Fraction
import unittest

from behavior_lab.recovery_limit import score_limit


class RecoveryLimitTests(unittest.TestCase):
    def test_identical_distributions_force_chance_accuracy(self):
        result, aliases = score_limit({"a": (Fraction(1, 2),), "b": (Fraction(1, 2),)}, 4)
        self.assertEqual(result, 0.5)
        self.assertEqual(aliases, [["a", "b"]])

    def test_hard_separation_allows_perfect_prediction(self):
        result, aliases = score_limit({"a": (Fraction(1),), "b": (Fraction(0),)}, 4)
        self.assertEqual(result, 1)
        self.assertEqual(aliases, [])

    def test_one_bernoulli_trial_with_overlap(self):
        result, _ = score_limit({"a": (Fraction(3, 4),), "b": (Fraction(1, 4),)}, 1)
        self.assertEqual(result, 0.75)


if __name__ == "__main__":
    unittest.main()
