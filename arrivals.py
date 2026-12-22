"""Reproducible per-second Poisson demand, ordered N, S, E, W."""
from math import exp
from random import Random

SCENARIOS = ("Balanced", "Unbalanced", "Rush hour", "Surge", "Reversal")
LOW = (0.15, 0.15, 0.15, 0.15)
HEAVY = (0.54, 0.47, 0.13, 0.10)


def rates(scenario, progress):
    if scenario == "Balanced":
        return (0.30,) * 4
    if scenario == "Unbalanced":
        return HEAVY
    if scenario == "Rush hour":
        return (0.46,) * 4 if 0.25 <= progress < 0.75 else LOW
    if scenario == "Surge":
        return (0.15, 0.15, 0.90, 0.15) if 0.4 <= progress < 0.6 else LOW
    if scenario == "Reversal":
        return HEAVY if progress < 0.5 else HEAVY[2:] + HEAVY[:2]
    raise ValueError(f"Choose one of {SCENARIOS}")


def poisson(rate, rng):
    """Knuth's product method for small rates in vehicles/second."""
    if not 0 <= rate <= 10:
        raise ValueError("Rate must be in [0, 10]")
    threshold = exp(-rate)
    product, count = rng.random(), 0
    while product > threshold:
        count += 1
        product *= rng.random()
    return count


def generate(scenario="Balanced", duration=300, seed=None):
    if type(duration) is not int or duration <= 0:
        raise ValueError("Use a positive integer duration")
    rng = Random(seed)
    return tuple(tuple(poisson(rate, rng) for rate in rates(scenario, t / duration))
                 for t in range(duration))


if __name__ == "__main__":
    for name in SCENARIOS:
        print(name, tuple(map(sum, zip(*generate(name, seed=7)))))
