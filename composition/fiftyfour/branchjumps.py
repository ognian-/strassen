"""Complementary determinants and the price of choosing a six-label order."""

from collections import Counter
from itertools import combinations, permutations
from math import comb

from ..liv_pilot.branches import reduce_rows
from .branchcycles import circuit


def row(q, a):
    p = [1]
    for x in a:
        p = [(v - x * u) % q for u, v in zip(p + [0], [0] + p)]
    return p


def scheme(q, a, k, e):
    m = len(a)
    d = m - k - 1
    w = d + e
    assert 1 <= e <= k + 1 and d >= 1
    b = a[:w]
    leave = [row(q, [b[(i + j) % w] for j in range(1, e)]) for i in range(w)]
    read = [
        circuit(q, a, [(i + j) % w for j in range(e + 1)] + list(range(w, m)))
        for i in range(w)
    ]
    chords = [[x, y, 1] for x, y, _ in leave] if e == 3 else None
    bad = []
    for I in combinations(range(w), e):
        rest = [t for i, t in enumerate(read) if i not in I]
        miss = [leave[i] for i in I]
        gap = e - len(reduce_rows(miss, q))
        assert gap == d - len(reduce_rows(rest, q))
        if chords is not None:
            X, Y, Z = [chords[i] for i in I]
            det = (X[0] - Z[0]) * (Y[1] - Z[1]) - (X[1] - Z[1]) * (Y[0] - Z[0])
            assert gap == int(det % q == 0)
        if gap:
            bad.append(I)
    assert e > 2 or not bad
    return bad


def orders():
    assignments = list(permutations(range(6)))
    # Rotation and reversal preserve the physical window family.
    choices = [p for p in assignments if p[0] == 0 and p[1] < p[-1]]

    def normalize(v):
        i = v.index(0)
        v = v[i:] + v[:i]
        return v if v[1] < v[-1] else (0, *v[:0:-1])

    counts = {p: len(scheme(7, p, 2, 3)) for p in choices}
    missed = [
        sum(
            1 << j
            for j, a in enumerate(assignments)
            if counts[normalize(tuple(a[i] for i in P))]
        )
        for P in choices
    ]
    assert len({x.bit_count() for x in missed}) == 1
    # Cover all assignments by some installed window order.
    checks = []
    for k in range(1, len(choices) + 1):
        smallest = None
        which = None
        total = 0
        # A simultaneous renaming takes the first prescription to the identity.
        for ext in combinations(range(1, len(choices)), k - 1):
            t = missed[0]
            for i in ext:
                t &= missed[i]
            z = t.bit_count()
            if smallest is None or z < smallest:
                smallest = z
                which = (0, *ext)
            if not z:
                total += 1
        checks.append([k, smallest, total])
        if total:
            return {
                "choices": len(choices),
                "distribution": sorted(Counter(counts.values()).items()),
                "orders": [choices[i] for i in which],
                "minimum_uncovered_and_covers_through_identity": checks,
                "assignment_count": len(assignments),
                "witness": scheme(7, choices[0], 2, 3),
            }


def run(times, inputs):
    result = {}
    counts = {}
    for q in (5, 7, 11, 13, 17):
        for m in range(4, min(10, q) + 1):
            for k in range(2, m - 1):
                for e in range(1, k + 2):
                    v = scheme(q, tuple(range(m)), k, e)
                    t = counts.setdefault(e, [0, 0, 0, 0])
                    t[0] += 1
                    t[1] += comb(m - k - 1 + e, e)
                    t[2] += int(bool(v))
                    t[3] += len(v)
                    if v and e not in result:
                        result[e] = [q, m, k, e, v[0]]
    return {
        "columns": "erasures instances sets defective_instances defective_sets",
        "summary": [[k, *v] for k, v in sorted(counts.items())],
        "first": list(result.values()),
        "orders": orders(),
    }
