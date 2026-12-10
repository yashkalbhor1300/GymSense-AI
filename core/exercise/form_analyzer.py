import math


class FormAnalyzer:
    """
    Prototype squat form analyzer using MediaPipe pose landmarks.
    Intended for side-view squat analysis.
    """

    def analyze(self, shoulder, hip, knee, ankle):
        points = [shoulder, hip, knee, ankle]

        visibility = min(
            getattr(point, "visibility", 0)
            for point in points
        )

        if visibility < 0.5:
            return {
                "depth": "Unavailable",
                "back": "Unavailable",
                "lean_angle": None,
                "feedback": "Move into full camera view"
            }

        # Approximate squat depth using hip and knee vertical positions.
        if hip.y >= knee.y:
            depth = "Depth target reached"
            depth_feedback = "Good depth"
        else:
            depth = "Not deep enough"
            depth_feedback = "Try lowering your hips slightly"

        # Estimate torso lean relative to vertical.
        dx = shoulder.x - hip.x
        dy = shoulder.y - hip.y

        lean_angle = math.degrees(
            math.atan2(abs(dx), abs(dy))
        )

        if lean_angle > 55:
            back = "Excessive forward lean"
            back_feedback = "Try keeping your chest more upright"
        elif lean_angle > 40:
            back = "Moderate forward lean"
            back_feedback = "Keep your chest lifted"
        else:
            back = "Torso position steady"
            back_feedback = "Torso position looks steady"

        feedback = f"{depth_feedback}. {back_feedback}."

        return {
            "depth": depth,
            "back": back,
            "lean_angle": round(lean_angle, 1),
            "feedback": feedback
        }
