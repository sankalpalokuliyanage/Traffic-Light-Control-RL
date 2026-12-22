import csv
import unittest

from main import OUT, NAMES, SCENARIOS, generate, controller, run


class BenchmarkTests(unittest.TestCase):
    def test_reproduce_all_trials(self):
        seen = set()
        with (OUT / "trials.csv").open() as f:
            for row in csv.DictReader(f):
                name, scenario, seed = row["name"], row["scenario"], int(row["seed"])
                trace = generate(scenario, seed=seed)
                metrics = run(controller(name, seed+1000), trace)
                for key, value in metrics.items():
                    self.assertAlmostEqual(value, float(row[key]), delta=0.000006)
                seen.add((name, scenario, seed))
        self.assertEqual(seen, {(n,s,i) for n in NAMES for s in SCENARIOS
                                for i in range(10000,10020)})
