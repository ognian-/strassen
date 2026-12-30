"""Exact Boolean response prices including the separated spare sets."""

from collections import Counter
from fractions import Fraction as Q
from itertools import combinations

from ..fiftysix.firstballs import (
    audit,
    ball,
    capacity,
    five,
    mixed,
    ordinary,
    send,
    table,
)


def protected_spares(x, read):
    """Five coordinates. Spend two protected bits on the last clean list."""
    roots = ((0, 7), (25, 30))
    spares = ({10, 13, 18, 21}, {11, 12, 19, 20})
    H = [ball(5, i) | ball(5, j) for i, j in roots]
    sides = [H[k] | spares[k] for k in range(2)]
    b = read(x in sides[1])
    if read(x in H[b], True):
        i, j = roots[b]
        return (i, j)[read(x in ball(5, j), True)], 1
    C = spares[b]
    residual = sorted(sides[b ^ 1])
    T = set(residual[:4])
    if not read(x in C | T):
        pool = sorted(C | set(residual[4:]))
        return pool[send(pool.index(x), read, 4)], 0
    if not read(x in C):
        pool = sorted(C | T)
        return pool[send(pool.index(x), read, 3)], 0
    return sorted(C)[send(sorted(C).index(x), lambda v: read(v, True), 2)], 0


def six_design():
    halves = ((0, 7, 25, 30), (42, 45, 51, 52))
    full = set(range(64))

    def region(cs):
        return set.union(*(ball(6, x) for x in cs))

    old = [region(c) for c in halves]
    holes = full - old[0] - old[1]
    result = []
    for s, H in enumerate(old):
        # Flip the same coordinate of every centre on the other side.
        cs = tuple(x ^ 1 for x in halves[1 - s])
        extra = region(cs)
        C = extra & holes
        T = full - H - extra
        assert (len(H), len(extra), len(C), len(T)) == (28, 28, 4, 8)
        result.append((H, halves[s], C, extra, cs, T))
    assert set.union(*(H | C for H, _, C, *_ in result)) == full
    return result


def crossed(x, read):
    design = six_design()
    b = read(x not in design[0][0] | design[0][2])
    H, old, C, extra, cs, T = design[b]
    if read(x in H, True):
        i = next(i for i, y in enumerate(old) if x in ball(6, y))
        return old[send(i, lambda v: read(v, True), 2)], 1
    if not read(x in C | T):
        # A lie here can only add the four clean spares, all inside extra.
        assert x in extra
        i = next(i for i, y in enumerate(cs) if x in ball(6, y))
        return cs[send(i, read, 2)], 1
    # C is clean, T spent. Split both into equal halves with protection.
    d = sorted(C) if x in C else sorted(T)
    half = read(d.index(x) >= len(d) // 2, True)
    if read(x in C, True):
        return sorted(C)[2 * half + read(d.index(x) % 2, True)], 0
    return sorted(T)[4 * half + send(d.index(x) % 4, read, 2)], 0


def regions():
    # Coordinates are (bill, protected, ordinary, abstention cap).
    a, l, r = Q(1, 5), Q(1, 9), Q(1, 8)
    hi = Q(2, 15)
    ends = (r, hi)
    return [
        [(1, 1 - 6 * u, u, 1 - 6 * u) for u in (l, r)],
        [(1, 1 - 6 * u, u, a) for u in ends],
        [(1, a, u, (1 - u) / 2 - a) for u in ends]
        + [(1, (1 - u) / 2 - a, u, a) for u in ends],
        [(1, Q(1, 3) - u, u, Q(1, 3) - u) for u in ends]
        + [(1, 1 - 3 * u - 2 * a, u, a) for u in ends],
        [(1, a, hi, a)],
    ]


def prices():
    halves = []
    for H, old, C, ext, cs, T in six_design():
        choices = []
        allowed = [x for x in range(64) if ball(6, x).isdisjoint(H)]
        for group in combinations(allowed, 4):
            support = set.union(*(ball(6, j) for j in group))
            if len(support) == 28 and C <= support:
                choices.append(group)
        assert cs in choices or tuple(sorted(cs)) in choices
        halves.append([old, sorted(C), cs, sorted(T), len(choices)])
    q = Q(1, 2)
    curve = [
        (Q(1, 5), 2),
        (Q(1, 4), Q(9, 4)),
        (Q(5, 16), Q(45, 16)),
        (Q(1, 3), Q(17, 6)),
        (Q(3, 8), 3),
    ]
    result = []
    for n, segment in [(5, x) for x in regions()] + [
        (6, [(v, q, u, q) for u, v in curve[i : i + 2]]) for i in range(len(curve) - 1)
    ]:
        cells = table(n, segment)
        lower = len(capacity(cells, True)) - 1
        assert lower < (1 << n)
        result.append([n, [[str(z) for z in row] for row in segment], lower, cells])
    candidates = {}
    for n, policy in [
        (5, five),
        (5, protected_spares),
        (6, ordinary),
        (6, mixed),
        (6, crossed),
    ]:
        candidates[policy.__name__] = audit(n, policy)
    return {"six": halves, "capacity": result, "runs": candidates}


def deadline_split():
    """One noisy transverse read, on the physical price triples."""
    from ..fiftyfive.inspectionword import family
    from ..fiftysix.markerdates import deadlines

    out = []
    for m in (3, 4, 8, 12, 24):
        D = deadlines(family(m)[m:] + family(m)[:m], 100 * m, 1, 2 * m + 1)
        assert D[0][0] == 2 and all(r[1] == 2 * m + 1 for r in D[m:])
        assert all(r[0] == 2 * m + 1 for r in D[1:m])

        def test(i, changed, m=m):
            t = 0

            def ask(value):
                nonlocal t
                t += 1
                return bool(value) ^ (t == changed)

            if ask(i == 0):
                if ask(i == 0):
                    return t, 0, False
                # Disagreement, no false answers left.
                if ask(i == 0):
                    return t, 2, True
                s = ask(i < m)
                return t, (0 if s else 1), False
            left = ask(i < m)
            # On the side opposite the report, all candidates are spent.
            opposite = range(m, 2 * m) if left else range(1, m)
            for k in opposite:
                if ask(i == k):
                    # Either a spent truth or a newly spent lie.
                    success = ask(i == k)
                    return t, int(left == success), False
            if left and ask(i == 0):
                # The only truthful positive was already spent. Every
                # candidate is low and can use the third action together.
                return t, 2, True
            return t, (0 if left else 1), False

        hist = Counter()
        for i in range(2 * m):
            for bad in range(test(i, -1)[0] + 1):
                t, a, spent = test(i, bad)
                assert t <= m + 3 and D[i][a] >= t
                assert not spent or 1 <= bad <= t
                hist[t] += 1
        assert max(hist) == m + 3
        out.append([m, sorted(hist.items())])
    return out
