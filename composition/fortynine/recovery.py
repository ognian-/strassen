"""One substitution or erasure in a four-question feedback tree."""

from functools import cache
from itertools import combinations

from ..fortyeight.recovery import compatibility


def solve(n, edges, depth):
    full = (1 << n) - 1

    @cache
    def tree(clean, dirty, k):
        if all((clean | dirty) & e != e for e in edges):
            return ()
        if not k:
            return None
        for probe in range(1 << (n - 1)):
            cases = []
            for right in [full ^ probe, probe, 0]:
                a = clean & right
                b = (dirty & right) | (clean & ~right)
                z = tree(a, b, k - 1)
                if z is None:
                    break
                cases.append(z)
            else:
                return (probe, cases)

    return tree(full, 0, depth)


def run(times, inputs):
    result = []
    for n in range(3, 8):
        edges = [(1 << j) | (1 << ((j + 1) % n)) for j in range(n)]
        rows = [solve(n, edges, d) for d in (3, 4, 5)]
        result.append(
            [
                n,
                [r is not None for r in rows],
                next((r for r in rows if r is not None), None),
            ]
        )
    for h in (26, 27, 30, 31):
        for table in compatibility(h)[:1]:
            assert all(
                not table[(1 << i) | (1 << j)] for i, j in combinations([1, 3, 4], 2)
            )
    return result
