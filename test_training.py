import unittest
from training import run, train, REWARDS
from controllers import FixedTime


class TrainingTests(unittest.TestCase):
    def test_wait_includes_backlog(self):
        trace = [(0, 0, 1, 0)] * 5
        m = run(FixedTime(), trace)
        self.assertEqual((m["wait"], m["max_wait"], m["reward"]), (3, 5, -15))
        self.assertEqual(run(FixedTime(), trace, mode="queue")["reward"], -5)
        self.assertEqual(run(FixedTime(), [(0,)*4])["gap"], 0)
        self.assertEqual(run(FixedTime(), [(0,)*4]*35, mode="combined")["reward"], -10)

    def test_repeatable_and_frozen(self):
        for mode in REWARDS:
            a, h = train(mode, 10, 60)
            b, other = train(mode, 10, 60)
            run(a, [(0,1,0,1)]*50)
            self.assertEqual(h, other)
            self.assertEqual(a.q, b.q)
