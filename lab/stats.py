"""Wilson score interval for a proportion (D8: every rate is reported with one)."""

import math


def wilson(successes, n, z=1.959964):
    """95% Wilson interval (low, high) for successes out of n."""
    if n == 0:
        return (0.0, 1.0)
    p = successes / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return (max(0.0, centre - half), min(1.0, centre + half))
