"""A marked degree, its parallel mass and the greatest positive multiplicity."""

from collections import Counter
from math import comb

from ..sixty import movement_lines as m
from . import movement_mark as p
from ._write import emit


def sparse(D, h, d, high):
    n = len(D)
    left = n - h
    M = left - high
    t = D.count(max(D)) if M == 1 else 0
    N = left - t
    total = comb(left, 2) - d
    hits = set()
    for z in range(N - 3):
        if z == 1 or (z and h):
            continue
        for a in range(2, (N - z) // 2 + 1):
            b = N - z - a
            r = [a, b] + ([z] if z else [])
            if (not t and min(r) != M) or sum(comb(j, 2) for j in r) != total:
                continue
            for x in range(a):
                for y in range(b):
                    if (z and (x or y)) or not p.side(a, x, h) or not p.side(b, y, h):
                        continue
                    if p.board(h, a, b, t, z, x, y) == D:
                        hits.add((z, tuple(sorted(((a, x), (b, y))))))
    assert len(hits) == 1
    return hits.pop()


def run():
    tally = Counter()
    for n in range(5, 13):
        for other, left, right, h in m.models(n):
            if not right or not m.contracts(other, left, right, h):
                continue
            D = m.profile(other, left, right, h)
            vals = [sum(left), sum(right), *other]
            rows = [n - h - j for j in vals for _ in range(j)]
            d = sum(rows) // 2
            assert not h or D.count(d) >= h
            key = sparse(D, h, d, max(rows))
            assert key == p.recover(D, h, sorted(vals))
            tally[h > 0, 1 in vals, any(z > 1 for z in other)] += 1
    return sorted(tally.items())


if __name__ == "__main__":
    emit(run)
