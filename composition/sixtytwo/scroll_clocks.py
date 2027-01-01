"""Exact fractional clocks, oriented events and interior exponents on the singular controls."""

from fractions import Fraction
from itertools import pairwise, product
from math import floor

from ..sixtyone.orbit import A, V
from ._write import emit

PAIRED = (1, 32, 1, 32, 1, 32)


def clock(w, q):
    hits = {Fraction(0), Fraction(33)}
    for t, b in zip(w, q, strict=True):
        assert b
        for n in range(min(0, b), max(0, b) + 1):
            u = Fraction(33 * n - t, b)
            if 0 < u < 33:
                hits.add(u)
    times = sorted(hits)
    hist = [Fraction(0)] * 7
    first = None
    for left, right in pairwise(times):
        s = (left + right) / 2
        m = [a - 33 * floor((a + s * b) / 33) for a, b in zip(w, q, strict=True)]
        assert all(0 < a + s * b < 33 for a, b in zip(m, q, strict=True))
        assert not sum(m) % 33
        p = sum(m) // 33
        hist[p] += right - left
        if p < 3 and first is None:
            m[0] += 33 * (2 - p)
            assert sum(m) == 66
            first = [str(s), m]
    assert sum(i * x for i, x in enumerate(hist)) == 99
    return [list(map(str, hist)), first]


def run():
    subsets = [
        sum(x * y for x, y in zip(A, key, strict=True)) % 33
        for key in product(range(2), repeat=6)
        if 0 < sum(key) < 6
    ]
    assert all(subsets) and len(subsets) == 62
    for w in V.values():
        assert sum(w) == 99
        assert len({(i * x) % 11 for x in w[:5] for i in (-1, 1)}) == 10
    controls = []
    for k in range(34, 51):
        q = (k - 3, 3 - k, 2, -2, 1, -1)
        assert not sum(q) and sum(max(0, x) for x in q) == k
        assert clock(PAIRED, q) == [["0", "0", "0", "33", "0", "0", "0"], None]
        h, z = clock(A, q)
        assert z
        controls.append([k, h, z])
    return {"proper_subsets": subsets, "zero_crossing_control": controls}


if __name__ == "__main__":
    emit(run)
