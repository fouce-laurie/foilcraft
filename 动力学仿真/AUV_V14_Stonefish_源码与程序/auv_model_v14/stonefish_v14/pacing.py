"""Wall-clock scheduling only; the solver still advances every fixed sample."""


class ContinuousPacer:
    def __init__(self):
        self.generation = 0
        self.due = None

    def reset(self):
        self.generation += 1
        self.due = None

    def begin(self, now):
        if self.due is None:
            self.due = now
        return self.generation

    def advance(self, simulated_seconds, now, generation):
        # A pause, restore or new run invalidates an older in-flight batch.
        if generation != self.generation or self.due is None:
            return 0.
        self.due += simulated_seconds
        return self.remaining(now)

    def remaining(self, now):
        return max(0., self.due - now) if self.due is not None else 0.
