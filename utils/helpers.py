import math


def calculate_angle(a, b, c):
    """
    Calculate the angle ABC using three 2D or 3D points.
    """
    if a is None or b is None or c is None:
        return None

    ba = [a[i] - b[i] for i in range(2)]
    bc = [c[i] - b[i] for i in range(2)]

    magnitude_ba = math.sqrt(sum(x * x for x in ba))
    magnitude_bc = math.sqrt(sum(x * x for x in bc))

    if magnitude_ba == 0 or magnitude_bc == 0:
        return None

    cosine = sum(ba[i] * bc[i] for i in range(2)) / (
        magnitude_ba * magnitude_bc
    )

    cosine = max(-1.0, min(1.0, cosine))

    return math.degrees(math.acos(cosine))
