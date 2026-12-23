"""Price row and column requests independently at the second erasure."""

from itertools import product

from ..fortythree.chiral import solve


def run(times, inputs):
    out = []
    for a, b in product([0, 2, 7, 17], repeat=2):
        u, n = solve(False, 4, a, b, 2)
        v, m = solve(True, 4, a, b, 2)
        out.append([a, b, n, m, [[x, y] for x, y in zip(u, v) if x != y], u[-1]])
    return out
