import unittest
from arrivals import generate, rates, SCENARIOS


class ArrivalTests(unittest.TestCase):
    def test_traces(self):
        for name in SCENARIOS:
            trace = generate(name, 31, 42)
            self.assertEqual(trace, generate(name, 31, 42))
            self.assertEqual(len(trace), 31)
            self.assertTrue(all(len(row) == 4 and min(row) >= 0 for row in trace))

    def test_mean_and_bursts(self):
        values = [x for row in generate("Balanced", 10000, 7) for x in row]
        self.assertAlmostEqual(sum(values)/len(values), 0.3, delta=0.015)
        self.assertGreater(max(values), 1)

    def test_changes(self):
        self.assertGreater(rates("Surge", .5)[2], rates("Surge", .6)[2])
        self.assertEqual(rates("Reversal", .5)[2:], rates("Reversal", 0)[:2])
        with self.assertRaises(ValueError):
            generate("unknown")
