"""One longer delay block and one deeper residual precision."""

from .delay import envelope


def run(times, inputs):
    result = []
    for m, n in [(81, 4), (243, 3), (243, 2)]:
        for rate in [12658, 12650, 12640, 12630, 12620, 12610, 12600, 12590]:
            a = envelope(m, n, rate)
            result.append([m, n, rate, a])
            if not a:
                break
    return result
