"""Two weighted Walsh half-sums with disjoint address pairs and a singleton."""

from collections import Counter
from itertools import combinations, product


def run(times, inputs):
    hist = Counter()

    def sign(i, y):
        return (-1) ** ((i & y).bit_count() % 2)

    for ids in combinations(range(1, 16), 4):
        a = ids[0]
        for b in ids[1:]:
            c, d = sorted(set(ids) - {a, b})
            for p, q in product((-1, 1), repeat=2):
                U = {y for y in range(16) if sign(a ^ b, y) == p}
                V = {y for y in range(16) if sign(c ^ d, y) == q}
                assert len(U) == len(V) == 8
                if U & V:
                    assert {sign(a ^ c, y) for y in U & V} == {-1, 1}
                else:
                    assert sum(sign(a, y) for y in U) == sum(sign(c, y) for y in V) == 0
                hist[len(U & V)] += 1
    return sorted(hist.items())
