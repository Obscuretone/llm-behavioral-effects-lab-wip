"""Rebuild the frozen score cards from recorded answer letters, without inference."""

import hashlib
import json
from pathlib import Path
from random import Random

from behavior_lab import blind, judge, recovery_limit, tasks
from behavior_lab.profiles import BASE_RATES, PROFILES


class Answers:
    def __init__(self, letters):
        self.remaining = iter(letters)

    def __call__(self, prompt, allowed="ABCD"):
        letter = next(self.remaining, None)
        if letter is None or letter not in allowed:
            raise ValueError("Missing or invalid recorded answer")
        return letter

    def finish(self, rows, expected):
        if next(self.remaining, None) is not None:
            raise ValueError("Unused recorded answers")
        encoded = json.dumps(rows, sort_keys=True, separators=(",", ":")).encode()
        if hashlib.sha256(encoded).hexdigest() != expected:
            raise ValueError("Reconstructed rows differ from the recorded experiment")


def replay(data):
    run = data["run"]
    if run["baseline_rates"] != BASE_RATES or run["profile_shifts"] != {
        name: p.shifts for name, p in PROFILES.items()
    }:
        raise ValueError("Profile rates differ from the recorded run")
    answers = Answers(data["task_letters"])
    trials = tasks.run_trials(answers, run["items_per_task"], run["seed"])
    answers.finish(trials, data["trials_sha256"])

    fitted, cases = blind.evaluate(trials, data["split_seed"])
    answers = Answers(data["judge_letters"])
    summary, cards = judge.profile_experiment(answers, cases, fitted, Random(judge.SEED))
    answers.finish(cards, data["cards_sha256"])

    _, held_out = blind.split_items(trials, data["split_seed"])
    means = recovery_limit.class_means(held_out, run)
    ceiling, groups = recovery_limit.score_limit(means, blind.PROBES)
    return summary, ceiling, groups


if __name__ == "__main__":
    source = Path(__file__).with_name("observations.json")
    result, limit, duplicates = replay(json.loads(source.read_text(encoding="utf-8")))
    print("Verified the task and score-card records against both original digests.")
    print(f"Qwen2.5 1.5B           {result['forced_correct']}/{result['n']} correct")
    print(f"Answers of D           {result['forced_guess_counts']['D']}/{result['n']}")
    print(f"Statistical classifier {result['statistical_correct']}/{result['n']} correct")
    print(f"Best expected accuracy {limit:.1%} at {blind.PROBES} draws per task")
    print("Settings with identical distributions")
    for group in duplicates:
        print("  " + ", ".join(group))
