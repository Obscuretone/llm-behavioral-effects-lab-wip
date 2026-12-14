import unittest

from behavior_lab.judge import score_card
from behavior_lab.profiles import BASE_RATES


class JudgeTests(unittest.TestCase):
    def test_score_card_does_not_use_the_case_label(self):
        counts = dict.fromkeys(BASE_RATES, 5)
        fitted = {"baseline": dict.fromkeys(BASE_RATES, 0.5)}
        data = {"correct_by_axis": counts, "hidden_generator": "SENTINEL"}
        prompt = score_card(data, fitted, {"A": "baseline"}, abstention=True)
        data["hidden_generator"] = "SECOND_SENTINEL"
        self.assertEqual(prompt, score_card(data, fitted, {"A": "baseline"}, abstention=True))
        self.assertNotIn("baseline", prompt)


if __name__ == "__main__":
    unittest.main()
