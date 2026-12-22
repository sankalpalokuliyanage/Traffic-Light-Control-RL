"""All controllers obey the environment's legal action mask."""
from random import Random


class RandomController:
    def __init__(self, seed=7):
        self.rng = Random(seed)

    def choose(self, env):
        return self.rng.choice(env.available_actions())


class FixedTime:
    def choose(self, env):
        legal = env.available_actions()
        if len(legal) == 1:
            return legal[0]
        return env.SWITCH if env.green_elapsed >= 30 else env.KEEP


class QueueBased:
    def choose(self, env):
        legal = env.available_actions()
        if len(legal) == 1:
            return legal[0]
        n, s, e, w = env.state[:4]
        demand = (n+s, e+w)
        return env.SWITCH if demand[1-env.phase] > demand[env.phase] else env.KEEP
