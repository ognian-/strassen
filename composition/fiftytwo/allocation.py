"""Cumulative deadlines with joint two-role Hall cuts and actual distinct starts."""

from collections import Counter, defaultdict
from itertools import permutations, product

from ..fiftyone.allocation import bound, delayed_colors, horizon, visits
from .common import old


def small():
    # Two service dates, one then two pairs in each of two layers.
    # Label membership never changes. The second group arrives later.
    A = (0, 1, 5, 8)
    B = (3, 2, 4, 7)

    def layer(x, y):
        assert x % 9 != y % 9
        return int(x % 3 == y % 3)

    def runs(n):
        return [p for p in permutations(B[:n]) if sum(map(layer, A[:n], p)) == n // 2]

    first = runs(2)
    last = runs(4)
    joint = [p for p in last if p[:2] in first]
    assert first and last and not joint
    dist = lambda p: min(
        sum(x != y for x, y in zip(p, r))
        for q in first
        for r in [(*q, *B[2:]), (*q, *B[2:][::-1])]
    )
    retained = sorted(
        Counter(sum(x == y for x, y in zip(p, first[0])) for p in last).items()
    )
    return [A, B, first, last, retained, min(map(dist, last))]


def local(levels, depth):
    from ..fiftyone.allocation import buckets

    out = []
    for v in levels:
        W = bound(v) // depth
        cuts = []
        for r in range(depth):
            q = 3**r
            val = sum(
                min(
                    bound(v[i::q]),
                    sum(bool(x) for x in v[i::q])
                    - max(
                        sum(bool(x) for x in v[i + k * q :: (3 * q)]) for k in range(3)
                    ),
                )
                for i in range(q)
            )
            cuts.append(val)
        assert min(cuts) >= W
        h = buckets(v, 3**depth)
        out.append(
            [
                W,
                cuts,
                min(min(len(a + c), len(b + c), len(a + b + c) // 2) for a, b, c in h),
            ]
        )
    return out


def allocate(levels, depth, targets, reconstruct=None):
    import numpy as np
    from scipy.optimize import Bounds, LinearConstraint, milp
    from scipy.sparse import coo_matrix

    m = len(levels)
    q = 3**depth
    N = len(levels[0])

    def first(x, b):
        return next((d + 1 for d, u in enumerate(levels) if u[x] & b), m + 1)

    ages = [(first(x, 1), first(x, 2)) for x in range(N)]
    # Every two prefixes of the role lists must fit in the union.
    ids = list(product(range(m + 1), repeat=2))[1:]
    cuts = {ij: [0] * q for ij in ids}
    for x, (a, b) in enumerate(ages):
        for i, j in ids:
            cuts[i, j][x % q] += int(a <= i or b <= j)
    targets = [0, *targets]
    margin = [
        [i, j, sum(u) - depth * (targets[i] + targets[j])] for (i, j), u in cuts.items()
    ]
    rows = []
    cols = []
    lo = []
    hi = []
    arcs = []
    for t in range(1, m + 1):
        for r in range(depth):
            k = targets[t] - targets[t - 1]
            for i in range(q):
                for sign in (-1, 1):
                    j = (i + sign * 3**r) % q
                    rows.append(len(lo))
                    cols.append(len(arcs))
                    arcs.append((i, j, r, t))
            lo.append(k)
            hi.append(k)
    for (a, b), caps in cuts.items():
        for j, (u, v, r, t) in enumerate(arcs):
            for d, x in [(a, u), (b, v)]:
                if t <= d:
                    rows.append(len(lo) + x)
                    cols.append(j)
        lo.extend([0] * q)
        hi.extend(caps)
    C = coo_matrix(([1.0] * len(rows), (rows, cols)), shape=(len(lo), len(arcs)))
    s = milp(
        [0] * len(arcs),
        integrality=1,
        bounds=Bounds(0, np.inf),
        constraints=LinearConstraint(C, lo, hi),
        options={"mip_rel_gap": 0},
    )
    if not s.success:
        return [margin, None, s.message]
    T = np.rint(s.x).astype(int)
    assert (T >= 0).all() and (C @ T >= lo).all() and (C @ T <= hi).all()
    plan = [(*z, int(c)) for z, c in zip(arcs, T) if c]
    return [
        margin,
        plan,
        (reconstruct or physical)(levels, depth, targets[1:], plan, ages),
    ]


def physical(levels, depth, targets, plan, ages=None):
    if ages is None:
        ages = [
            tuple(
                next((d + 1 for d, v in enumerate(levels) if v[x] & b), len(levels) + 1)
                for b in (1, 2)
            )
            for x in range(len(levels[0]))
        ]
    q = 3**depth
    cells = defaultdict(list)
    for k, (i, j, r, t, n) in enumerate(plan):
        assert n > 0 and 1 <= t <= len(levels) and 0 <= r < depth
        assert (i - j) % 3**r == 0 and (i - j) % 3 ** (r + 1)
        for h in range(n):
            cells[i].append((0, t, k, h))
            cells[j].append((1, t, k, h))
    supply = {}
    for i, needs in cells.items():
        pool = set(range(i, len(ages), q))
        for b, t, k, h in sorted(needs):
            x = min(
                (x for x in pool if ages[x][b] <= t),
                key=lambda x, b=b: (-ages[x][1 - b], x),
            )
            supply[k, h, b] = x
            pool.remove(x)
    assert len(set(supply.values())) == len(supply)
    hist = Counter()
    for k, (i, j, r, t, n) in enumerate(plan):
        for h in range(n):
            x, y = supply[k, h, 0], supply[k, h, 1]
            assert (
                x % q == i
                and y % q == j
                and levels[t - 1][x] & 1
                and levels[t - 1][y] & 2
            )
            hist[t, r] += 1
    assert all(
        sum(hist[t, r] for t in range(1, h + 1)) == k
        for h, k in enumerate(targets, 1)
        for r in range(depth)
    )
    return [len(supply), sorted(hist.items())]


def data(t, s):
    D = [horizon(t) * k // 10 for k in (6, 8, 10)]
    if s:
        return D, list(visits(t, s, D).values())
    v = delayed_colors(t, 3, 4)
    ends = [len(v) * k // 10 for k in (6, 8, 10)]
    return ends, [v[:j] + bytearray(len(v) - j) for j in ends]


def run(times, inputs):
    z = small()
    out = []
    for x in old("allocation"):
        s, t = x["sign"], x["t"]
        dates, L = data(t, s)
        rows = local(L, 4)
        assert rows[-1][0] == x["joint"][0]
        R = allocate(L, 4, [row[0] for row in rows])
        out.append([t, s, dates, rows, R])
    return {"control": z, "rows": out}
