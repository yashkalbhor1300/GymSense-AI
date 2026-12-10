
import time


# Exercise-specific angle thresholds.
# These are initial prototype values and need real-world testing.
EXERCISE_CONFIGS = {
    "Squats": {
        "down_angle": 100,
        "up_angle": 155,
        "min_rep_seconds": 0.5,
        "joint": "knee"
    },
    "Push-ups": {
        "down_angle": 90,
        "up_angle": 155,
        "min_rep_seconds": 0.5,
        "joint": "elbow"
    },
    "Bicep Curls": {
        "down_angle": 55,
        "up_angle": 145,
        "min_rep_seconds": 0.4,
        "joint": "elbow"
    },
    "Shoulder Press": {
        "down_angle": 90,
        "up_angle": 155,
        "min_rep_seconds": 0.5,
        "joint": "elbow"
    },
    "Lunges": {
        "down_angle": 100,
        "up_angle": 155,
        "min_rep_seconds": 0.5,
        "joint": "knee"
    }
}


class ExerciseRepCounter:
    """
    Reusable angle-based repetition counter.

    The exercise must move from a high joint angle
    to a low angle and return to a high angle.
    """

    def __init__(
        self,
        down_angle=100,
        up_angle=155,
        min_rep_seconds=0.5
    ):
        if down_angle >= up_angle:
            raise ValueError(
                "down_angle must be smaller than up_angle"
            )

        self.down_angle = down_angle
        self.up_angle = up_angle
        self.min_rep_seconds = min_rep_seconds

        self.reps = 0
        self.stage = "UP"
        self.last_rep_time = 0

    def update(self, angle):
        if angle is None:
            return self.reps, self.stage

        now = time.monotonic()

        if self.stage == "UP":
            if angle < self.down_angle:
                self.stage = "DOWN"

        elif self.stage == "DOWN":
            if angle > self.up_angle:
                if (
                    now - self.last_rep_time
                    >= self.min_rep_seconds
                ):
                    self.reps += 1
                    self.last_rep_time = now

                self.stage = "UP"

        return self.reps, self.stage

    def reset(self):
        self.reps = 0
        self.stage = "UP"
        self.last_rep_time = 0


class SquatCounter(ExerciseRepCounter):
    """
    Backward-compatible squat counter.
    Existing imports and code will continue working.
    """

    def __init__(
        self,
        down_angle=100,
        up_angle=155,
        min_rep_seconds=0.5
    ):
        super().__init__(
            down_angle=down_angle,
            up_angle=up_angle,
            min_rep_seconds=min_rep_seconds
        )


def create_exercise_counter(exercise_name):
    """
    Create a counter using the selected exercise configuration.
    """

    if exercise_name not in EXERCISE_CONFIGS:
        raise ValueError(
            f"Unsupported exercise: {exercise_name}"
        )

    config = EXERCISE_CONFIGS[exercise_name]

    return ExerciseRepCounter(
        down_angle=config["down_angle"],
        up_angle=config["up_angle"],
        min_rep_seconds=config["min_rep_seconds"]
    )
