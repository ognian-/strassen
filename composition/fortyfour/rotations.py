from itertools import product

from ..fortythree.rotations import run as evaluate


def run(times, inputs):
    return evaluate(
        times, inputs, [(r, p) for p in product([1, 4], repeat=4) for r in (0, 1, 2)]
    )
