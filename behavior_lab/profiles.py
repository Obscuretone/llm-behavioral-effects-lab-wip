"""Seeded perturbations for explicitly tagged observations."""

from dataclasses import dataclass
from random import Random
from typing import Mapping, Sequence


BASE_RATES = {
    "attention": 0.25,
    "inhibition": 0.25,
    "retention": 0.25,
    "convergence": 0.25,
    "updating": 0.25,
}


@dataclass(frozen=True)
class Profile:
    name: str
    shifts: Mapping[str, float]
    source: str


PROFILES = {
    "cocaine": Profile(
        "Acute cocaine",
        {"attention": -0.20, "inhibition": 0.20},
        "https://pubmed.ncbi.nlm.nih.gov/27225696/",
    ),
    "lsd": Profile(
        "Acute LSD",
        {"convergence": 0.20},
        "https://pubmed.ncbi.nlm.nih.gov/35105186/",
    ),
    "cannabis": Profile(
        "Acute THC-dominant cannabis",
        {"retention": 0.20},
        "https://pmc.ncbi.nlm.nih.gov/articles/PMC7608353/",
    ),
    "adhd": Profile(
        "Adult ADHD",
        {"attention": 0.20},
        "https://onlinelibrary.wiley.com/doi/10.1002/wps.21374",
    ),
    "depression": Profile(
        "Major depressive disorder",
        {"updating": 0.20},
        "https://pubmed.ncbi.nlm.nih.gov/22642228/",
    ),
}


@dataclass(frozen=True)
class Observation:
    text: str
    axis: str | None = None
    altered: str = ""


def rates(profile: str = "baseline", *, inverted: bool = False) -> dict[str, float]:
    """Reflect the profile's shifts around the synthetic baseline when inverted."""
    shifts = {} if profile == "baseline" else PROFILES[profile].shifts
    sign = -1 if inverted else 1
    result = {axis: base + sign * shifts.get(axis, 0) for axis, base in BASE_RATES.items()}
    if any(not 0 <= rate <= 1 for rate in result.values()):
        raise ValueError("Profile and its inverse must stay within probability bounds")
    return result


def apply(
    observations: Sequence[Observation], probabilities: Mapping[str, float], rng: Random
) -> tuple[str, ...]:
    """Apply the caller's alternate observation text with the configured probability."""
    result = []
    for observation in observations:
        text = observation.text
        if observation.axis is not None:
            probability = probabilities[observation.axis]
            if not 0 <= probability <= 1:
                raise ValueError(f"Invalid probability for {observation.axis}")
            if rng.random() < probability:
                text = observation.altered
        if text:
            result.append(text)
    return tuple(result)


def construct_index() -> dict[str, tuple[str, ...]]:
    return {
        axis: tuple(key for key, profile in PROFILES.items() if axis in profile.shifts)
        for axis in BASE_RATES
    }
