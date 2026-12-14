"""Exact score-only accuracy ceiling for the known synthetic case generator."""

from collections import defaultdict
from fractions import Fraction
from itertools import product
from math import comb, fsum, prod

from .blind import correct


def class_means(data: dict, run: dict) -> dict[str, tuple[Fraction, ...]]:
    def probability(axis, shift):
        rows = data[axis]
        clean = sum(correct(row, "clean") for row in rows)
        changed = sum(correct(row, "altered") for row in rows)
        rate = Fraction(str(run["baseline_rates"][axis])) + shift
        return (clean + rate * (changed - clean)) / len(rows)

    def means(key: str | None, inverse: bool = False):
        offsets = run["profile_shifts"].get(key, {})
        sign = -1 if inverse else 1
        return tuple(probability(axis, Fraction(str(offsets.get(axis, 0))) * sign) for axis in data)

    result = {"baseline": means(None)}
    for key in run["profile_shifts"]:
        result[key] = means(key)
        result[f"{key}_inverse"] = means(key, True)
    return result


def score_limit(means: dict[str, tuple[Fraction, ...]], probes: int) -> tuple[float, list[list[str]]]:
    groups = defaultdict(list)
    for name, vector in means.items():
        groups[vector].append(name)
    active = [
        axis for axis in range(len(next(iter(groups))))
        if len({vector[axis] for vector in groups}) > 1
    ]
    powers = [comb(probes, count) for count in range(probes + 1)]
    likelihoods = []
    for vector in groups:
        likelihoods.append([
            [choose * float(vector[axis]) ** count * (1 - float(vector[axis])) ** (probes - count)
             for count, choose in enumerate(powers)]
            for axis in active
        ])
    # Shared axes have the same probability under every class and sum to one.
    accuracy = fsum(
        max(prod(axis[count] for axis, count in zip(vector, counts)) for vector in likelihoods)
        for counts in product(range(probes + 1), repeat=len(active))
    ) / len(means)
    return accuracy, [sorted(group) for group in groups.values() if len(group) > 1]
