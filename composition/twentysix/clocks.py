"""Physical mixed channels and product identifiability on the marked span."""

from itertools import combinations, permutations
from time import perf_counter
import json

from .common import get
from ..twentyfive import clocks as old
from ..twentyfive.clocks import S, add, mul


def times_box(a, b, scale=S):
    v = [x * y for x in a for y in b]
    return [min(v) // scale, -(-max(v) // scale)]


def det(m):
    lo = hi = 0
    for p in permutations(range(len(m))):
        sign = (-1) ** sum(a > b for i, a in enumerate(p) for b in p[i + 1 :])
        v = [sign, sign]
        for j, r in zip(p, m):
            v = times_box(v, r[j], 1)
        lo += v[0]
        hi += v[1]
    return [lo, hi]


def rank(a):
    # Certified full pivot elimination with outward rounding. Each pivot
    # excludes zero even without exploiting correlations between entries.
    m, n = len(a), len(a[0])
    rows = list(range(m))
    cols = list(range(n))
    out = []
    while a and a[0]:
        _, i, j = max(
            (max(x, -y), i, j)
            for i, row in enumerate(a)
            for j, (x, y) in enumerate(row)
        )
        x, y = a[i][j]
        assert x * y > 0
        out.append([rows.pop(i), cols.pop(j), [x, y]])
        inv = [S * S // y, -(-S * S // x)]
        v = a.pop(i)
        v.pop(j)
        for h, row in enumerate(a):
            k = times_box(row.pop(j), inv)
            a[h] = [add(r, mul(times_box(c, k), -1)) for r, c in zip(row, v)]
    return out


def channel(obs, bits, t, g, additive):
    if t == 0:
        base = [[S, S] for r in obs]
    else:
        base = [r[t] for r in obs]
    if additive:
        return [add(u, [g * b * S] * 2) for u, b in zip(base, bits)]
    return [mul(u, 1 + g * b) for u, b in zip(base, bits)]


def row(v):
    w = add(v[2], mul(v[0], -1))
    return [times_box(w, add(v[i], mul(w, 2))) for i in [0, 1, 4]]


def scan(obs, bits, additive, limit):
    menu = [(t, g) for g in range(1, limit + 1) for t in range(7)]
    data = [row(channel(obs, bits, t, g, additive)) for t, g in menu]
    winners = []
    dependent = []
    for ids in combinations(range(len(data)), 3):
        q = det([data[i] for i in ids])
        if q[0] * q[1] <= 0:
            dependent.append(ids)
        else:
            winners.append((max(q[0], -q[1]), ids, q))
    best = max(winners, default=None)
    return dict(
        menu=menu,
        rows=data,
        through_two=[1, len(data), len(data) * (len(data) - 1) // 2],
        successful=winners,
        dependent=dependent,
        best=best,
    )


def extend(obs, bits, indices):
    cols = old.centres(obs, bits, 1)
    for i in indices:
        for c, r in zip(cols, channel(obs, bits, i, 1, True)):
            c.append(r)
    _, pairs = old.products(cols)
    # Once full row or column rank holds the identity and the reciprocal
    # itself give maps for erasure. Indices specify the pivot certificates.
    certs = [rank(old.old.reciprocal(list(zip(*tab)))) for tab in [cols, pairs]]
    return dict(indices=indices, pivots=certs, prices=list(map(len, certs)))


def normalized():
    # Order C0,C1,C4,C2. Compare the symmetric matrices directly.
    u, v = [-1, 0, 0, 1], [0, 1, -1, 0]
    P = [2] * 4
    factors = [
        [a + b for a, b in zip(P, k)]
        for k in (u, v, [0] * 4, [x + y for x, y in zip(u, v)])
    ]
    assert all(min(c) > 0 and sum(c) == 8 for c in factors)
    f, g, h, k = factors
    diff = [
        [f[i] * g[j] + f[j] * g[i] - h[i] * k[j] - h[j] * k[i] for j in range(4)]
        for i in range(4)
    ]
    assert diff == [[u[i] * v[j] + u[j] * v[i] for j in range(4)] for i in range(4)]
    return dict(factors=factors, doubled=diff, denominator=8)


def run(times, inputs):
    p = get("clocks")
    obs, bits = p["observations"], p["bits"]
    assert bits == old.marks(get("recovery"))
    assert obs[0] == obs[2] and obs[1] == obs[3]
    assert all(a[0][0] <= S <= a[0][1] for a in obs)
    t0 = perf_counter()
    rows, first = old.spreads(obs, bits)
    assert rows == p["events"] and first == p["first"]
    simple = old.compressed(obs)
    assert json.loads(json.dumps(simple)) == p["compressed"]
    # Multiplication by the label violates C2-C0=C3-C1 at positive times.
    for i in range(1, 7):
        assert obs[0][i][0] > obs[1][i][1]
    times["legacy"] = perf_counter() - t0
    t0 = perf_counter()
    a, b, c, d = [
        scan(obs, bits, additive, g) for additive in [True, False] for g in [1, 2]
    ]
    assert len(a["successful"]) == 20 and all(0 in r for r in a["dependent"])
    assert not c["successful"] and d["successful"]
    for item, multiplicative in [(a, False), (b, False), (c, True), (d, True)]:
        predicted = [
            r
            for r in combinations(range(len(item["menu"])), 3)
            if 0 in r
            or (multiplicative and max(r) < 7)
            or (7 in r and any(i in r and 7 + i in r for i in range(1, 7)))
        ]
        assert predicted == item["dependent"]
    sel = a["best"][1]
    # Any four marked rows work iff each of their triples gives rank three
    # modulo the old marked reading. One must also allow losing that reading.
    robust = []
    for ids in combinations(range(1, 7), 4):
        matrix = []
        for i in ids:
            v = channel(obs, bits, i, 1, True)
            matrix.append([v[j] for j in (0, 1, 4)] + [[-S, -S]])
        q = det(matrix)
        assert q[0] * q[1] > 0
        robust.append([max(q[0], -q[1]), ids, q])
    times["mixed"] = perf_counter() - t0
    t0 = perf_counter()
    costs = [extend(obs, bits, ids) for ids in [sel, max(robust)[1]]]
    times["reciprocal"] = perf_counter() - t0
    return dict(
        legacy=[len(simple["six"]), len(simple["five"])],
        normalized=normalized(),
        events=rows,
        first=first,
        scale=S,
        minimum=3,
        unit=a,
        additive=b,
        independent_unit=c,
        independent_multiplicative=d,
        robust=robust,
        erasure=costs,
    )
