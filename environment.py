"""Educational four-way intersection with straight traffic and FIFO queues.

One step covers five seconds (or the remaining episode time). Supply arrivals
as one (north, south, east, west) tuple per second. No arrivals by default.
The timings and service capacity are simulation assumptions only.
"""
from collections import deque
from typing import NamedTuple


class State(NamedTuple):
    north: int
    south: int
    east: int
    west: int
    phase: int  # 0 = NS, 1 = EW. During clearance, identifies outgoing pair.
    green_elapsed: int
    clearance_left: int  # 4..2 yellow, 1 all red, 0 green


class TrafficIntersectionEnvironment:
    KEEP, SWITCH = range(2)
    NS, EW = range(2)
    DIRECTIONS = ("N", "S", "E", "W")
    MIN_GREEN = 10
    MAX_GREEN = 60
    YELLOW = 3
    ALL_RED = 1
    INTERVAL = 5
    num_actions = 2

    def __init__(self, duration=300):
        if type(duration) is not int or duration <= 0:
            raise ValueError("Duration must be a positive integer in seconds.")
        self.duration = duration
        self.reset()

    def reset(self):
        self.queues = [deque() for _ in self.DIRECTIONS]
        self.phase = self.NS
        self.time = self.green_elapsed = self.clearance_left = 0
        self.arrived = self.passed = self.switches = 0
        self.total_wait = self.max_wait = 0
        self.peak_queue = 0
        self.wait_by_lane = [0] * 4
        self.arrivals_by_lane = [0] * 4
        return self.state

    @property
    def state(self):
        return State(*(len(q) for q in self.queues), self.phase,
                     self.green_elapsed, self.clearance_left)

    @property
    def done(self):
        return self.time >= self.duration

    @property
    def lights(self):
        """Signal colors for the next second, ordered N, S, E, W."""
        if self.clearance_left == 0:
            color = "green"
        elif self.clearance_left > self.ALL_RED:
            color = "yellow"
        else:
            color = "red"
        return tuple(color if i // 2 == self.phase else "red" for i in range(4))

    def available_actions(self):
        if self.done:
            return []
        return self.allowed(self.green_elapsed, self.clearance_left)

    @classmethod
    def allowed(cls, elapsed, clearance):
        if clearance or elapsed < cls.MIN_GREEN:
            return [cls.KEEP]
        if elapsed == cls.MAX_GREEN:
            return [cls.SWITCH]
        return [cls.KEEP, cls.SWITCH]

    def _start_switch(self):
        self.switches += 1
        self.green_elapsed = 0
        self.clearance_left = self.YELLOW + self.ALL_RED

    def _tick(self, arrivals):
        # The maximum can fall between two five-second decisions.
        if self.green_elapsed == self.MAX_GREEN:
            self._start_switch()

        self.last_lights = self.lights
        for i, (queue, count, light) in enumerate(zip(self.queues, arrivals, self.last_lights)):
            self.arrivals_by_lane[i] += count
            queue.extend([self.time] * count)
            self.arrived += count
            # At most one car per green approach leaves immediately.
            if light == "green" and queue:
                queue.popleft()
                self.passed += 1
            # Every remaining car waits one second, including unfinished trips.
            self.total_wait += len(queue)
            self.wait_by_lane[i] += len(queue)
            if queue:
                self.max_wait = max(self.max_wait, self.time + 1 - queue[0])

        self.peak_queue = max(self.peak_queue, sum(map(len, self.queues)))
        self.time += 1
        if self.clearance_left:
            self.clearance_left -= 1
            if not self.clearance_left:
                self.phase = 1 - self.phase
        else:
            self.green_elapsed += 1

    def step(self, action, arrivals=None, *, watch=None):
        """Return (state, negative vehicle-seconds waited, done).

        KEEP lets the signal clock run, including compulsory clearance.
        SWITCH begins clearance now. Illegal actions leave the state unchanged.
        """
        if self.done:
            raise RuntimeError("Episode finished. Call reset() first.")
        if type(action) is not int or action not in self.available_actions():
            raise ValueError(f"Choose a legal action from {self.available_actions()}.")
        seconds = min(self.INTERVAL, self.duration - self.time)
        if arrivals is None:
            arrivals = [(0, 0, 0, 0)] * seconds
        if (not isinstance(arrivals, (list, tuple)) or len(arrivals) != seconds
                or any(not isinstance(row, (tuple, list)) or len(row) != 4
                       or any(type(n) is not int or n < 0 for n in row)
                       for row in arrivals)):
            raise ValueError(f"Provide {seconds} rows of four nonnegative integers.")

        before = self.total_wait
        if action == self.SWITCH:
            self._start_switch()
        for row in arrivals:
            self._tick(row)
            if watch is not None:
                watch(self, row)
        return self.state, before - self.total_wait, self.done

    def render(self):
        lines = [f"Time {self.time:3d}s   Passed {self.passed}   "
                 f"Waiting cost {self.total_wait} vehicle-seconds"]
        for name, color, queue in zip(self.DIRECTIONS, self.lights, self.queues):
            lines.append(f"{name}  {color:6}  {len(queue):3}  " + "#" * min(32, len(queue)))
        return "\n".join(lines)


if __name__ == "__main__":
    env = TrafficIntersectionEnvironment(duration=30)
    print(env.render())
    for action in (env.KEEP, env.KEEP, env.SWITCH, env.KEEP, env.KEEP, env.SWITCH):
        # Repeat the same five seconds of demand to make the demo reproducible.
        traffic = [(1, 0, 1, 0), (0, 1, 0, 1), (0, 0, 1, 0),
                   (1, 0, 0, 0), (0, 0, 0, 0)]
        state, reward, done = env.step(action, traffic)
        print("\n", ("KEEP", "SWITCH")[action], "  Reward", reward)
        print(env.render())
