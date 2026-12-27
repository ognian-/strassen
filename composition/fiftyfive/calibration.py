"""Loss of the base AND singleton and four-axis corruption on two-edge forests."""

from collections import Counter
from fractions import Fraction
from itertools import combinations

from ..fiftyfour._multiaxis import SLOTS, E, P, S, eqs, reduce, reps
from ..fiftyfour.forestfault import adequate, obstruction_family


def pair(i, j, e):
    return tuple(
        [int(bool(e & 1)), int(bool(e & 2))]
        + [-int(x & e == e) for x in SLOTS[i]]
        + [int(x & e == e) for x in SLOTS[j]]
        + [-1]
    )


def feasible(rows):
    # First two unknowns are free singleton changes. The other coordinates are
    # positive losses and a strictly positive logarithmic base difference.
    r = reduce(rows)
    n = len(rows[0])
    pivots = {next(i for i, t in enumerate(row) if t): row for row in r}
    free = [j for j in range(n) if j not in pivots]
    assert min(free, default=n) >= 2
    A = set()
    for j in range(2, n):
        if j in pivots:
            q = tuple(-pivots[j][i] for i in free)
        else:
            q = tuple(int(i == j) for i in free)
        A.add(q)
    # Strict inequalities. Free variables have their own positivity rows.
    for _ in free:
        if any(max(q) <= 0 for q in A):
            return False
        good = set()
        for q in A:
            if q[0] == 0:
                good.add(q[1:])
            if q[0] > 0:
                for t in A:
                    if t[0] < 0:
                        good.add(
                            tuple(
                                q[0] * i - t[0] * k
                                for i, k in zip(t[1:], q[1:], strict=True)
                            )
                        )
        A = good
    return not A


def shifted():
    counts = Counter()
    left = []
    for i, j, t, d in reps(2):
        if d < 0:
            continue
        r = reduce([row + (-3,) for k, row in enumerate(eqs(i, j, d)) if k not in t])
        if any(min(u[2:]) >= 0 and any(u[2:]) for u in r if u[:2] == (0, 0)):
            counts["eliminate"] += 1
            continue
        if not feasible(r):
            counts["positive"] += 1
            continue
        counts["remain"] += 1
        flags = [
            h
            for h in range(2)
            if feasible(r + [tuple(int(k == h) for k in range(len(r[0])))])
        ]
        possible = [e for e in E if feasible(r + [pair(i, j, e)])]
        omitted = [63 ^ S[y] for y in t]
        a, b = P[i], P[j]
        assert len(flags) <= 1
        if flags:
            change = 2 if flags == [0] else 1
            assert a == b and len(a) == 1 and a[0].bit_count() == 3
            assert a[0] & change
            assert omitted[0] | omitted[1] == a[0]
        if possible:
            assert a == b == (7,) and len(possible) == 3
            assert possible in ([9, 17, 33], [10, 18, 34])
        if len(a) == len(b) == 1 and a[0] in E and b[0] in E:
            assert a == b
        left.append([a, b, omitted, flags, possible])
    assert len(left) == 31
    return dict(counts), left


def witness(c):
    # Raw base c. Two positive components at 01 and 23. Specify squared
    # magnitudes. Check positive definiteness of C and of I+C separately.
    s = [4 * c**3] * 2 + [Fraction(4)] * 4
    h = [q / c for q in s]
    g = {3: Fraction(99, 100) / c**3, 12: Fraction(99, 100)}
    off = {}
    for e, f in g.items():
        i, j = (k for k in range(6) if e >> k & 1)
        off[e] = h[i] * h[j] * (1 - f)
        assert 0 < off[e] < (h[i] - 1) * (h[j] - 1) < h[i] * h[j]

    def read(q):
        z = c
        for i, k in enumerate(h):
            if q >> i & 1:
                z *= k
        for e, f in g.items():
            if q & e == e:
                z *= f
        return z

    return [
        str(c),
        list(map(str, s)),
        list(map(str, off.values())),
        [str(read(q)) for q in S],
        [str(read(q)) for q in E],
    ]


def run(times, inputs):
    counts, left = shifted()
    old = obstruction_family()
    fixed = [sum(adequate(s) for s in combinations(E, k)) for k in range(6)]
    assert fixed == [0] * 5 + [72]
    a, b = witness(Fraction(1)), witness(Fraction(16, 15))
    assert [s for s, x, y in zip(S, a[3], b[3], strict=True) if x != y] == [60]
    assert a[1][2:] == b[1][2:]
    assert all(x != y for x, y in zip(a[4], b[4], strict=True))
    # Every singleton truthful. Recover base from raw four-sets using the
    # number of four-sets meeting every component in at most one label.
    unhit = Counter(sum(all((s & v).bit_count() <= 1 for v in p) for s in S) for p in P)
    assert min(unhit) == 3
    return {
        "unknown_base": counts,
        "patterns": left,
        "two_edges": [a, b],
        "old_lower": len(old),
        "fixed": fixed,
        "independent_sets": sorted(unhit.items()),
    }
