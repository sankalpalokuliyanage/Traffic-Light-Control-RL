from tempfile import TemporaryDirectory
from pathlib import Path
import unittest

from agent import QAgent, encode
from environment import TrafficIntersectionEnvironment as Traffic


class AgentTests(unittest.TestCase):
    def test_relative_bins(self):
        self.assertEqual(encode((0,3,1,7,0,10,0)), encode((1,7,0,3,1,10,0)))
        self.assertNotEqual(encode((0,3,1,7,0,10,0)), encode((0,4,1,7,0,10,0)))

    def test_legal_bootstrap_and_terminal(self):
        env = Traffic(10)
        agent = QAgent(alpha=1, gamma=0.5)
        start = env.state
        env.step(0)
        middle = env.state
        agent.q[encode(middle)] = [-4, 999]
        self.assertEqual(agent.choose(env), 0)
        agent.update(start, 0, -3, env)
        self.assertEqual(agent.q[encode(start)][0], -5)
        env.step(0)
        agent.update(middle, 0, -3, env)
        self.assertEqual(agent.q[encode(middle)][0], -3)
        with TemporaryDirectory() as folder:
            path = Path(folder) / "test.json"
            agent.save(path)
            self.assertEqual(QAgent.load(path).q, agent.q)
