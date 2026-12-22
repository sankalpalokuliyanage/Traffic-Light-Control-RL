"""Reproduce all training logs and paired comparisons."""
import csv
from pathlib import Path
from statistics import mean

from agent import QAgent
from arrivals import generate, SCENARIOS
from controllers import FixedTime, QueueBased, RandomController
from training import REWARDS, run, train

OUT = Path(__file__).parent / "results"
NAMES = ("Random", "Fixed", "Queue") + tuple("Q-"+m for m in REWARDS)


def controller(name, seed):
    if name in NAMES[:3]:
        return {"Random": RandomController(seed), "Fixed": FixedTime(), "Queue": QueueBased()}[name]
    if name not in NAMES:
        raise ValueError(name)
    return QAgent.load(OUT / (name + ".json"))


def write(name, rows):
    with (OUT/name).open("w", newline="", encoding="utf8") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({k: round(v, 5) if isinstance(v, float) else v for k,v in row.items()})


def main():
    OUT.mkdir(exist_ok=True)
    for mode in REWARDS:
        a, history = train(mode)
        a.save(OUT / f"Q-{mode}.json")
        write(f"{mode}.csv", history)

    trials, summary = [], []
    for scenario in SCENARIOS:
        for seed in range(10000, 10020):
            trace = generate(scenario, seed=seed)
            for name in NAMES:
                metrics = run(controller(name, seed+1000), trace)
                trials.append(dict(scenario=scenario, seed=seed, name=name, **metrics))
    for scenario in (*SCENARIOS, "All"):
        for name in NAMES:
            group = [r for r in trials if r["name"] == name and
                     (scenario == "All" or scenario == r["scenario"])]
            summary.append(dict(scenario=scenario, name=name,
                                **{k: mean(r[k] for r in group) for k in metrics}))
    write("trials.csv", trials)
    write("summary.csv", summary)


if __name__ == "__main__":
    main()
