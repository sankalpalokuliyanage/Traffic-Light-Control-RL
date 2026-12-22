import unittest

from environment import TrafficIntersectionEnvironment as Traffic


class IntersectionTests(unittest.TestCase):
    def test_fifo_service_and_wait(self):
        env = Traffic(2)
        state, reward, done = env.step(env.KEEP, [(3, 1, 2, 0), (1, 0, 0, 0)])
        self.assertEqual(state[:4], (2, 0, 2, 0))
        self.assertEqual(list(env.queues[0]), [0, 1])
        self.assertEqual((env.arrived, env.passed, env.max_wait), (7, 3, 2))
        self.assertEqual(reward, -8)
        self.assertTrue(done)
        self.assertEqual(env.available_actions(), [])
        with self.assertRaises(RuntimeError):
            env.step(env.KEEP)
        self.assertEqual(env.reset(), (0, 0, 0, 0, 0, 0, 0))
        self.assertEqual(env.total_wait, 0)

    def test_minimum_and_clearance(self):
        for seconds, color in [(1, "yellow"), (2, "yellow"), (3, "red"),
                               (4, "red"), (5, "red")]:
            with self.subTest(seconds=seconds):
                env = Traffic(10 + seconds)
                env.step(env.KEEP)
                with self.assertRaises(ValueError):
                    env.step(env.SWITCH)
                env.step(env.KEEP)
                self.assertEqual(env.available_actions(), [0, 1])
                env.step(env.SWITCH, [(1, 1, 1, 1)] * seconds)
                self.assertEqual(env.lights[0], color)
                self.assertEqual(env.lights[2], "green" if seconds >= 4 else "red")
                self.assertEqual(env.passed, 2 if seconds == 5 else 0)

    def test_maximum_at_decision(self):
        env = Traffic()
        for _ in range(12):
            env.step(env.KEEP)
        self.assertEqual(env.available_actions(), [env.SWITCH])
        with self.assertRaises(ValueError):
            env.step(env.KEEP)
        env.step(env.SWITCH)
        self.assertEqual((env.phase, env.green_elapsed), (env.EW, 1))

    def test_maximum_between_decisions(self):
        env = Traffic()
        env.step(env.KEEP)
        env.step(env.KEEP)
        env.step(env.SWITCH)
        for _ in range(12):
            env.step(env.KEEP)
        self.assertEqual((env.time, env.switches, env.clearance_left), (75, 2, 3))
        self.assertEqual(env.available_actions(), [env.KEEP])
        env.step(env.KEEP)
        self.assertEqual((env.phase, env.green_elapsed), (env.NS, 2))

    def test_invalid_inputs_are_atomic(self):
        env = Traffic()
        for action, rows in [(True, None), (2, None), (0, []),
                             (0, [(1, 0, 0, 1)] * 4 + [(0, -1, 0, 0)])]:
            with self.assertRaises(ValueError):
                env.step(action, rows)
            self.assertEqual((env.time, env.arrived), (0, 0))

    def test_conservation(self):
        env = Traffic(303)
        rewards = 0
        while not env.done:
            n = min(env.INTERVAL, env.duration - env.time)
            state, reward, _ = env.step(env.available_actions()[-1], [(1, 0, 0, 2)] * n)
            rewards += reward
            self.assertEqual(sum(state[:4]) + env.passed, env.arrived)
        self.assertEqual(env.time, 303)
        self.assertEqual(rewards, -env.total_wait)


if __name__ == "__main__":
    unittest.main()
