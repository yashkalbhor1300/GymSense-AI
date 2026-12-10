import time


class WorkoutTracker:
    def __init__(self):
        self.reset()

    def reset(self):
        self.start_time = None
        self.end_time = None
        self.sets = []
        self.is_active = False

    def start_workout(self):
        self.reset()
        self.start_time = time.monotonic()
        self.is_active = True

    def add_set(self, reps):
        if not self.is_active:
            return

        reps = max(0, int(reps))
        if reps > 0:
            self.sets.append(reps)

    def elapsed_seconds(self):
        if self.start_time is None:
            return 0

        end = self.end_time if self.end_time is not None else time.monotonic()
        return max(0, int(end - self.start_time))

    def total_reps(self, current_reps=0):
        return sum(self.sets) + max(0, int(current_reps))

    def finish_workout(self, current_reps=0):
        if self.is_active:
            self.add_set(current_reps)
            self.end_time = time.monotonic()
            self.is_active = False

    def format_duration(self):
        seconds = self.elapsed_seconds()
        minutes, seconds = divmod(seconds, 60)
        hours, minutes = divmod(minutes, 60)

        if hours:
            return f"{hours:02d}:{minutes:02d}:{seconds:02d}"

        return f"{minutes:02d}:{seconds:02d}"
