"""Plan costs from the 3-pair faces of the full four-row complete graph."""

from itertools import combinations, product

EDGES = tuple(combinations(range(4), 2))
P = frozenset(range(6))
R = [frozenset(j for j, p in enumerate(EDGES) if i in p) for i in range(4)]
D = []
for cycle in (False, True):
    groups = {}
    for j, (a, b) in enumerate(EDGES):
        d = min(b - a, 4 - b + a) if cycle else b - a
        groups.setdefault(d, set()).add(j)
    D.append(tuple(map(frozenset, groups.values())))


def plus(*terms):
    return tuple(map(sum, zip(*terms, strict=True)))


def prices(word):
    def size(k):
        return len({word[i] for i in k})

    def small(k):
        """One first-row answer is a star or triangle."""
        d = size(k)
        assert len(k) <= 3
        return (6 * d + 3 * max(0, d - 1), [0, 0, len(k), 5][d], 0)

    def receiver(k):
        if size(k) == 1:
            return [(6, 0, 0)]
        return [
            plus((3, len(k), 0), small(k & r), small(k - r))
            for r in R
            if k & r and k - r
        ]

    def questions(k, groups):
        cells = [c & k for c in groups if c & k]
        h = len(cells)
        if h > 1:
            for a in cells[:1] if h == 2 else cells:
                yield (h, 0, len(k)), a, k - a

    def sender(k, groups):
        if size(k) == 1:
            return [(6, 0, 0)]
        return [
            plus((12, 0, 0), q)
            for q, a, b in questions(k, groups)
            if size(a) == size(b) == 1
        ]

    def branch(k, groups):
        return [
            small(k),
            *(plus(q, small(a), small(b)) for q, a, b in questions(k, groups)),
        ]

    controls = set(receiver(P))
    active = set()
    for groups in D:
        for q, a, b in questions(P, groups):
            for fn in (receiver, lambda k, groups=groups: sender(k, groups)):
                for x, y in product(fn(a), fn(b)):
                    controls.add(plus(q, x, y))
            for r in R:
                controls.add(
                    plus(
                        q,
                        (3, 6, 0),
                        small(a & r),
                        small(a - r),
                        small(b & r),
                        small(b - r),
                    )
                )
        for r in R:
            for x, y in product(branch(r, groups), branch(P - r, groups)):
                if x[2] or y[2]:
                    active.add(plus((3, 6, 6), x, y))
    return sorted(controls), sorted(active)


def certify(word, least=2):
    C, A = prices(word)

    def common(x):
        b, t, r = x
        return b, 6 * b + t + r

    def fixed(x):
        b, t, r = x
        # At x=0 and at x=3-1/(2H), for H tending to infinity
        # and H=least. The last entry is the slope.
        return r, b + least * r, 3 * t + r, 2 * b + 2 * least * (3 * t + r) - t, t

    p, q = ([common(x) for x in a] for a in (C, A))
    u, v = ([fixed(x) for x in a] for a in (C, A))
    k = next(
        (i for i, (l, r) in enumerate(q) if all(l < a and r <= b for a, b in p)), None
    )
    covered = all(any(a <= l and b <= r for a, b in p) for l, r in q)
    high = next(
        (
            i
            for i, x in enumerate(v)
            if all(x[2] <= y[2] and x[3] <= y[3] and x[4] < y[4] for y in u)
        ),
        None,
    )
    early = all(any(all(y[j] <= x[j] for j in range(4)) for y in u) for x in v)
    late = all(any(all(y[j] <= x[j] for j in range(2, 5)) for y in u) for x in v)
    assert (k is None) == covered
    assert (high is None) == late and early
    assert high is None or k is not None
    return C, A, None if k is None else A[k], None if high is None else A[high]


def onepool(C, A):
    from fractions import Fraction as Q

    # Active lines are dominated at zero. No tariff is excluded by
    # requiring an open left endpoint for every strict interval.
    intervals = []
    for b, t, r in A:
        assert any(b + r >= a + z for a, s, z in C)
        low = Q(0)
        high = None
        for a, s, z in C:
            if t == s:
                if b + r >= a + z:
                    break
            else:
                edge = Q(a + z - b - r, t - s)
                if t > s:
                    high = edge if high is None else min(edge, high)
                else:
                    low = max(edge, low)
        else:
            if high is None or high > low:
                intervals.append((low, high))
    if not intervals:
        return None
    # Verify a single containing interval suffices in these cases.
    low = min(x for x, y in intervals)
    high = (
        None if any(y is None for x, y in intervals) else max(y for x, y in intervals)
    )
    assert (low, high) in intervals
    return (str(low), str(high) if high is not None else "infinity")


def catalog(rows):
    results = {}
    for w, h in rows:
        C, A, common, fixed = certify(w)
        a = onepool(C, A)
        assert bool(common) == (min(h[0][0][:3]) > h[0][0][-1])
        assert bool(fixed) == (min(h[1][0][:3]) > h[1][0][-1])
        names = "".join(map(str, w))
        results.setdefault((bool(common), bool(fixed), a), []).append(names)
        for k, (b, t, r) in enumerate([(12, 1, 1), (1, 64 * 114, 114), (0, 1, 0)]):
            p, q = [min(x * b + y * t + z * r for x, y, z in M) for M in (C, A)]
            v = h[k][0]
            assert min(v[:3]) == p
            assert min(v[:3] + [v[4]]) == min(p, q)
    return [[*k, X] for k, X in results.items()]
