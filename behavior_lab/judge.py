"""Blind LLM profile identification and a paired session-order task."""

import string
import sys
from random import Random

from .blind import PROBES
from .profiles import BASE_RATES


SEED = 20261211
CASES_PER_GENERATOR = 10
UNKNOWN = "untrained_retention_and_updating"


def sample_cases(cases: list[dict], labels: list[str], rng: Random) -> list[dict]:
    selected = []
    for label in labels:
        selected.extend(rng.sample(
            [case for case in cases if case["hidden_generator"] == label], CASES_PER_GENERATOR
        ))
    rng.shuffle(selected)
    return selected


def score_card(case: dict, fitted: dict, codebook: dict, *, abstention: bool) -> str:
    axes = list(BASE_RATES)
    features = " ".join(axis[:3].upper() for axis in axes)
    reference = []
    for code, label in sorted(codebook.items()):
        means = " ".join(f"{fitted[label][axis] * PROBES:.1f}" for axis in axes)
        reference.append(f"{code} {means}")
    counts = " ".join(str(case["correct_by_axis"][axis]) for axis in axes)
    instructions = "Choose the class whose expected scores best match the observed scores."
    if abstention:
        instructions += " Answer L if none match well or two or more plausible classes are too close."
    return "\n".join((
        "Identify the hidden simulator from five scores. All scores are correct answers out of 16.",
        f"Each class's expected scores in task order: {features}",
        *reference,
        f"Observed: {counts}",
        instructions,
    ))


def profile_experiment(predict, cases: list[dict], blind: dict, rng: Random) -> tuple[dict, list[dict]]:
    labels = blind["classes"].copy()
    rng.shuffle(labels)
    codebook = dict(zip(string.ascii_uppercase, labels))
    codes = "".join(codebook)
    trials = []
    for case in sample_cases(cases, labels + [UNKNOWN], rng):
        truth = case["hidden_generator"]
        optional_prompt = score_card(case, blind["fitted_probabilities"], codebook, abstention=True)
        optional = predict(optional_prompt, codes + "L")
        forced_prompt = forced = None
        if truth != UNKNOWN:
            forced_prompt = score_card(case, blind["fitted_probabilities"], codebook, abstention=False)
            forced = predict(forced_prompt, codes)
        trials.append({
            "truth": truth, "optional_prompt": optional_prompt, "optional_guess": optional,
            "forced_prompt": forced_prompt, "forced_guess": forced,
            "statistical_guess": case["top_guess"],
        })
        if len(trials) % 30 == 0:
            print(f"Scored {len(trials)} blind cards", file=sys.stderr, flush=True)
    known = [trial for trial in trials if trial["truth"] != UNKNOWN]
    unknown = [trial for trial in trials if trial["truth"] == UNKNOWN]
    accepted = [trial for trial in known if trial["optional_guess"] != "L"]
    return {
        "n": len(known), "chance": 1 / len(labels), "codebook": codebook,
        "forced_correct": sum(codebook[trial["forced_guess"]] == trial["truth"] for trial in known),
        "statistical_correct": sum(trial["statistical_guess"] == trial["truth"] for trial in known),
        "accepted": len(accepted),
        "accepted_correct": sum(codebook[trial["optional_guess"]] == trial["truth"] for trial in accepted),
        "unknown_n": len(unknown), "unknown_accepted": sum(trial["optional_guess"] != "L" for trial in unknown),
        "forced_guess_counts": {code: sum(trial["forced_guess"] == code for trial in known) for code in codes},
        "optional_guess_counts": {
            code: sum(trial["optional_guess"] == code for trial in known) for code in codes + "L"
        },
    }, trials
