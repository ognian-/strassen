from itertools import combinations

from ..fortythree import lifts


def run(times, inputs):
    return [
        [a, b, lifts.run(times, inputs, 2**a + 2**b)]
        for a, b in combinations(range(4), 2)
        if (a, b) != (0, 1)
    ]
