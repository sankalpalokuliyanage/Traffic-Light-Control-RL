import unittest
from arrivals import generate
from controllers import RandomController, FixedTime, QueueBased
from environment import TrafficIntersectionEnvironment as Traffic


class ControllerTests(unittest.TestCase):
    def test_thresholds(self):
        env = Traffic()
        for _ in range(2):
            env.step(0, [(0, 0, 1, 0)] * 5)
        self.assertEqual(QueueBased().choose(env), 1)
        self.assertEqual(FixedTime().choose(env), 0)
        for _ in range(4):
            env.step(0)
        self.assertEqual(FixedTime().choose(env), 1)

    def test_same_demand(self):
        trace = generate("Reversal", 303, 1)
        for controller in (RandomController(), FixedTime(), QueueBased()):
            env = Traffic(len(trace))
            signals = []
            while not env.done:
                env.step(controller.choose(env), trace[env.time:env.time+5],
                         watch=lambda e, row: signals.append(e.last_lights))
            self.assertEqual(len(signals), 303)
            self.assertTrue(all("green" not in (s[0],) or s[2]=="red" for s in signals))
            self.assertEqual(env.total_wait, sum(env.wait_by_lane))
            self.assertEqual(env.arrived, sum(map(sum, trace)))
