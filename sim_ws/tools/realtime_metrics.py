"""Measure model-clock progress against wall time, including transport/display."""
from collections import deque


class RealtimeWindow:
    def __init__(self, seconds=2.):
        self.seconds = seconds
        self.points = deque()

    def reset(self):
        self.points.clear()

    def record(self, started, before, finished, after):
        if self.points and before < self.points[-1][1] - 1e-9:
            self.reset()
        if not self.points:
            self.points.append((started, before))
        self.points.append((finished, after))
        while len(self.points) > 2 and self.points[1][0] < finished - self.seconds:
            self.points.popleft()

    def factor(self):
        if len(self.points) < 2:
            return None
        wall = self.points[-1][0] - self.points[0][0]
        return (self.points[-1][1] - self.points[0][1]) / wall if wall >= .25 else None
