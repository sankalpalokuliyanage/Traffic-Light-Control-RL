"""One simulation loop for evaluation, training and animation."""
from agent import QAgent
from arrivals import SCENARIOS, generate
from environment import TrafficIntersectionEnvironment

REWARDS = ("wait", "queue", "combined")


def run(controller, trace, *, learn=False, epsilon=0, mode="wait", watch=None):
    if mode not in REWARDS:
        raise ValueError("Unknown reward")
    env = TrafficIntersectionEnvironment(len(trace))
    score = 0
    while not env.done:
        state = env.state
        action = controller.choose(env, epsilon) if learn else controller.choose(env)
        switches = env.switches
        rows = trace[env.time:env.time + env.INTERVAL]

        def record(current, row):
            watch(current, row, state, action)

        _, reward, _ = env.step(action, rows, watch=record if watch else None)
        if mode == "queue":
            reward = -sum(map(len, env.queues))
        elif mode == "combined":
            excess = sum(max(0, env.time - q[0] - 30) for q in env.queues if q)
            reward -= 10 * (env.switches - switches) + excess
        if learn:
            controller.update(state, action, reward, env)
        score += reward

    means = [wait/n for wait, n in zip(env.wait_by_lane, env.arrivals_by_lane) if n]
    return dict(arrived=env.arrived, passed=env.passed, left=env.arrived-env.passed,
                wait=env.total_wait/max(1, env.arrived), max_wait=env.max_wait,
                queue=env.total_wait/env.time, peak=env.peak_queue,
                gap=max(means, default=0)-min(means, default=0),
                switches=env.switches, reward=score)


def train(mode="wait", episodes=1500, duration=300):
    agent = QAgent()
    history = []
    for i in range(episodes):
        name = SCENARIOS[i % len(SCENARIOS)]
        epsilon = max(.05, 1 - i / episodes)
        metrics = run(agent, generate(name, duration, i), learn=True,
                      epsilon=epsilon, mode=mode)
        history.append(dict(episode=i+1, scenario=name, epsilon=epsilon, **metrics))
    return agent, history
