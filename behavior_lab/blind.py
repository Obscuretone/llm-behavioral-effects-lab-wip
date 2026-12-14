"""Identify a synthetic generator from scores on previously unseen benchmark items."""

import math
from collections import Counter
from random import Random

from .profiles import BASE_RATES, PROFILES, rates


PROBES = 16
CASES_PER_LABEL = 100
THRESHOLD = 0.60


def split_items(rows: list[dict], seed: int) -> tuple[dict, dict]:
    rng = Random(seed)
    train, test = {}, {}
    for axis in BASE_RATES:
        # Keep repeated clean prompts together so they cannot cross the split.
        groups = {}
        for row in rows:
            if row["axis"] == axis:
                groups.setdefault(row["prompts"]["clean"], []).append(row)
        items = list(groups.values())
        if len(items) < 4:
            raise ValueError(f"Need at least four distinct items for {axis}")
        rng.shuffle(items)
        mid = len(items) // 2
        train[axis] = [row for group in items[:mid] for row in group]
        test[axis] = [row for group in items[mid:] for row in group]
    return train, test


def correct(row: dict, variant: str) -> bool:
    return row["answers"][variant] == row["correct"]


def fit(items: dict, settings: dict) -> dict:
    fitted = {}
    for label, probabilities in settings.items():
        fitted[label] = {}
        for axis, rows in items.items():
            p = probabilities[axis]
            successes = sum(
                (1 - p) * correct(row, "clean") + p * correct(row, "altered") for row in rows
            )
            fitted[label][axis] = (successes + 0.5) / (len(rows) + 1)
    return fitted


def draw_case(items: dict, probabilities: dict, rng: Random) -> dict[str, int]:
    counts = {}
    for axis, rows in items.items():
        correct_count = 0
        for row in rng.choices(rows, k=PROBES):
            variant = "altered" if rng.random() < probabilities[axis] else "clean"
            correct_count += correct(row, variant)
        counts[axis] = correct_count
    return counts


def decode(counts: dict[str, int], fitted: dict) -> tuple[str, float]:
    """Input features are only counts of correct responses per probe axis."""
    scores = {}
    for label, probabilities in fitted.items():
        scores[label] = sum(
            count * math.log(probabilities[axis])
            + (PROBES - count) * math.log1p(-probabilities[axis])
            for axis, count in counts.items()
        )
    highest = max(scores.values())
    winner = min(label for label, score in scores.items() if highest - score < 1e-12)
    posterior = 1 / sum(math.exp(score - highest) for score in scores.values())
    return winner, posterior


def evaluate(rows: list[dict], seed: int) -> tuple[dict, list[dict]]:
    train, test = split_items(rows, seed)
    settings = {"baseline": rates()}
    for key in PROFILES:
        settings[key] = rates(key)
        settings[key + "_inverse"] = rates(key, inverted=True)
    fitted = fit(train, settings)
    rng = Random(seed + 1)
    cases = []
    matrix = {label: Counter() for label in settings}
    for truth, probabilities in settings.items():
        for _ in range(CASES_PER_LABEL):
            counts = draw_case(test, probabilities, rng)
            winner, posterior = decode(counts, fitted)
            prediction = winner if posterior >= THRESHOLD else "uncertain"
            matrix[truth][winner] += 1
            cases.append({
                "correct_by_axis": counts, "top_guess": winner, "model_posterior": posterior,
                "prediction": prediction, "hidden_generator": truth,
            })
    accepted = [case for case in cases if case["prediction"] != "uncertain"]
    combined = {**rates("cannabis"), "updating": rates("depression")["updating"]}
    unknown_cases = []
    for _ in range(CASES_PER_LABEL):
        counts = draw_case(test, combined, rng)
        winner, posterior = decode(counts, fitted)
        unknown_cases.append({
            "correct_by_axis": counts, "top_guess": winner, "model_posterior": posterior,
            "prediction": winner if posterior >= THRESHOLD else "uncertain",
            "hidden_generator": "untrained_retention_and_updating",
        })
    return {
        "seed": seed, "n": len(cases), "classes": list(settings), "chance": 1 / len(settings),
        "probes_per_axis": PROBES, "train_items_by_axis": {axis: len(rs) for axis, rs in train.items()},
        "test_items_by_axis": {axis: len(rs) for axis, rs in test.items()}, "threshold": THRESHOLD,
        "forced_accuracy": sum(case["top_guess"] == case["hidden_generator"] for case in cases) / len(cases),
        "coverage": len(accepted) / len(cases),
        "accepted": len(accepted),
        "unknown_cases": len(unknown_cases),
        "unknown_accepted": sum(case["prediction"] != "uncertain" for case in unknown_cases),
        "answered_accuracy": (
            sum(case["prediction"] == case["hidden_generator"] for case in accepted) / len(accepted)
            if accepted else None
        ),
        "confusion_counts_forced": {truth: dict(counts) for truth, counts in matrix.items()},
        "fitted_probabilities": fitted,
    }, cases + unknown_cases
