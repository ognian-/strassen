"""Both service orders with adaptive stopping on noisy equality replies."""

from .common import get


def run(times, inputs):
    result = []
    for i, fee, r, A, B, joint in get("quotes"):
        choices = []
        for x in range(4):
            for depth in (0, 1):
                y = x ^ (1 << depth)
                for side in range(2):
                    # Install an exception even on replies that never trigger reversal.
                    price = A[1 + (y if side else x)][0] + B[1 + (x if side else y)][0]
                    choices.append([price, x, y, depth + 2, side])
        best = min(choices)
        result.append(
            [i, fee, r, min(joint[1:]), joint[0], best, min(joint[1:]) - best[0]]
        )
    return result
