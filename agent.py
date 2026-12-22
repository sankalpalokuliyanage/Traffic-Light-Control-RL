"""Tabular Q-learning in phase-relative coordinates."""
from bisect import bisect_left
import json
from pathlib import Path
from random import Random


def encode(state):
    n, s, e, w, phase, elapsed, clearance = state
    pairs = (n+s, e+w)
    # Treat NS and EW identically. Retain the mandatory timing constraints.
    return (bisect_left((0, 3, 7, 12, 20), pairs[phase]),
            bisect_left((0, 3, 7, 12, 20), pairs[1-phase]),
            min(elapsed // 5, 6), elapsed == 60, clearance)


class QAgent:
    def __init__(self, seed=7, alpha=0.15, gamma=0.9):
        self.rng = Random(seed)
        self.alpha, self.gamma = alpha, gamma
        self.q = {}

    def choose(self, env, epsilon=0):
        legal = env.available_actions()
        if epsilon and self.rng.random() < epsilon:
            return self.rng.choice(legal)
        values = self.q.get(encode(env.state), (0, 0))
        return max(legal, key=values.__getitem__)

    def update(self, state, action, reward, env):
        target = reward
        if not env.done:
            nxt = self.q.get(encode(env.state), (0, 0))
            target += self.gamma * max(nxt[a] for a in env.available_actions())
        row = self.q.setdefault(encode(state), [0.0, 0.0])
        row[action] += self.alpha * (target - row[action])

    def save(self, path):
        data = dict(alpha=self.alpha, gamma=self.gamma,
                    rows=[[key, row] for key, row in sorted(self.q.items())])
        Path(path).write_text(json.dumps(data, indent=None), encoding="utf8")

    @classmethod
    def load(cls, path):
        data = json.loads(Path(path).read_text(encoding="utf8"))
        agent = cls(alpha=data["alpha"], gamma=data["gamma"])
        agent.q = {tuple(key): row for key, row in data["rows"]}
        return agent
