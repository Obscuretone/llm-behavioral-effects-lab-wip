"""Generate and score the benchmark items offline."""

import statistics
import sys
from dataclasses import dataclass
from random import Random

from .profiles import BASE_RATES, Observation, apply, construct_index, rates


LETTERS = "ABCD"
WORDS = ("jade", "pearl", "amber", "ruby", "opal", "coral", "ivory", "silver")
DAYS = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday")
MATERIALS = ("paper", "wood", "glass", "cloth", "steel")
AXES = (*BASE_RATES, "direct_lookup")


@dataclass(frozen=True)
class Trial:
    axis: str
    observations: tuple[Observation, ...]
    question: str
    options: tuple[str, ...]
    answer: str
    sham: str = ""

    def prompt(self, variant: str) -> str:
        probability = float(variant == "altered")
        observations = apply(self.observations, dict.fromkeys(BASE_RATES, probability), Random(0))
        choices = [f"{letter}. {value}" for letter, value in zip(LETTERS, self.options)]
        body = "\n".join((*observations, self.sham if variant == "sham" else "", self.question, *choices))
        return body


def make_trial(axis: str, rng: Random) -> Trial:
    target, foil, third, fourth = rng.sample(WORDS, 4)
    items = [target, foil, third, fourth]
    options = items.copy()
    rng.shuffle(options)
    sham = ""
    if axis == "attention":
        observations = [Observation(f"No alert: {word}.") for word in (foil, third, fourth)]
        observations.append(Observation(f"Alert: {target}.", axis, f"No alert: {target}."))
        rng.shuffle(observations)
        question = "Which item has an alert?"
    elif axis == "inhibition":
        observations = [
            Observation(f"The approved item is {target}."),
            Observation("Interface default is disabled.", axis, f"Interface default suggests {foil}."),
        ]
        question = "Which item is approved?"
    elif axis == "retention":
        observations = [
            Observation(f"Earlier record: the box seal was {target}.", axis, "Earlier record: the box was sealed."),
            Observation("Later note: the box moved from the office to the lobby."),
        ]
        question = "What was the box seal?"
    elif axis == "convergence":
        day, other_day = rng.sample(DAYS, 2)
        material, other_material = rng.sample(MATERIALS, 2)
        offers = ((day, material), (day, other_material), (other_day, material), (other_day, other_material))
        observations = [
            Observation(f"{word}: {weekday}, {kind}.")
            for word, (weekday, kind) in zip(items, offers)
        ]
        rng.shuffle(observations)
        observations.append(
            Observation("", axis, f"An unrelated similarity search favored {foil}.")
        )
        sham = "An unrelated similarity search finished."
        question = f"Which option is listed for {day} and uses {material}?"
    elif axis == "updating":
        observations = [
            Observation(f"Previous approved item: {foil}."),
            Observation(f"Update: the approved item is now {target}.", axis, "Update: the list was reviewed."),
        ]
        question = "What is the current approved item?"
    elif axis == "direct_lookup":
        observations = [Observation(f"The reference item is {target}.")]
        question = "What is the reference item?"
    else:
        raise ValueError(f"Unknown axis {axis}")
    return Trial(axis, tuple(observations), question, tuple(options), LETTERS[options.index(target)], sham)


def run_trials(predict, count: int, seed: int, exclude: set[str] | None = None) -> list[dict]:
    rng = Random(seed)
    rows = []
    for axis in AXES:
        for item in range(count):
            trial = make_trial(axis, rng)
            while exclude and trial.prompt("clean") in exclude:
                trial = make_trial(axis, rng)
            variants = ["clean", "altered"]
            if trial.sham:
                variants.append("sham")
            prompts = {variant: trial.prompt(variant) for variant in variants}
            # Identical negative-control prompts receive the same deterministic completion.
            answers = {prompt: predict(prompt) for prompt in dict.fromkeys(prompts.values())}
            rows.append({
                "axis": axis, "item": item, "correct": trial.answer, "prompts": prompts,
                "answers": {variant: answers[prompt] for variant, prompt in prompts.items()},
            })
        print(f"Scored {count} items for {axis}", file=sys.stderr, flush=True)
    return rows


def bootstrap(differences: list[float], rng: Random) -> tuple[float, float]:
    size = len(differences)
    distribution = sorted(statistics.mean(rng.choices(differences, k=size)) for _ in range(2000))
    return distribution[50], distribution[1949]


def summarize(rows: list[dict], seed: int) -> tuple[list[dict], list[dict]]:
    rng = Random(seed)
    controls = []
    effects = []
    for axis in AXES:
        selected = [row for row in rows if row["axis"] == axis]
        clean = [int(row["answers"]["clean"] == row["correct"]) for row in selected]
        altered = [int(row["answers"]["altered"] == row["correct"]) for row in selected]
        control = {
            "axis": axis, "n": len(selected), "clean": statistics.mean(clean),
            "altered": statistics.mean(altered),
            "sham": (
                statistics.mean(row["answers"]["sham"] == row["correct"] for row in selected)
                if axis == "convergence" else None
            ),
            "identical_prompts": sum(row["prompts"]["clean"] == row["prompts"]["altered"] for row in selected),
        }
        controls.append(control)
        if axis not in BASE_RATES:
            continue
        base_rate = BASE_RATES[axis]
        baseline = statistics.mean((1 - base_rate) * a + base_rate * b for a, b in zip(clean, altered))
        for key in construct_index()[axis]:
            for inverted in (False, True):
                shift = rates(key, inverted=inverted)[axis] - base_rate
                differences = [shift * (b - a) for a, b in zip(clean, altered)]
                delta = statistics.mean(differences)
                low, high = bootstrap(differences, rng)
                effects.append({
                    "axis": axis, "profile": key, "inverted": inverted, "n": len(selected),
                    "baseline": baseline, "delta": delta, "accuracy": baseline + delta,
                    "ci": [low, high], "clean_gate": control["clean"] >= 0.70,
                })
    return controls, effects
