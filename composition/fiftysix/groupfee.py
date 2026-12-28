"""One threshold and key type for every recipient. Test on a second set of tapes."""

from hashlib import sha256
from itertools import pairwise
from time import perf_counter

from ..fiftyfive.cachegroups import charge, trace, u
from ..fiftyfour.common import past

TTL = (None, 1, 4)
H = (1, 2, 4, 8)
MODE = [(0, 0)] + [(r, j) for r in range(2, 34) for j in (0, 1)]


def tally(panels, h, ttl):
    T = [[0] * 9 for _ in MODE]
    for lines in panels:
        raw = sum(event[1] for event in lines) * h
        T[0][0] += raw
        cache = {}
        key = [None] * 34
        threshold = 2
        for g, n, *_ in lines:
            while threshold <= min(33, n):
                key[threshold] = g
                threshold += 1
        for i, (r, j) in enumerate(MODE[1:], 1):
            t = key[r], j
            if t not in cache:
                cache[t] = charge(lines, key[r], j, ttl, h)
            for k, v in enumerate(cache[t]):
                if k == 8:
                    T[i][k] = max(T[i][k], v)
                else:
                    T[i][k] += v
    return T


def combine(table):
    N = len(table[0])
    rows = []
    for i in range(N):
        v = [sum(row[i][j] for row in table) for j in range(8)]
        v[0] += 7 * int(i != 0)
        rows.append([*v, max(row[i][8] for row in table)])
    return rows


def envelope(lines):
    out = []
    for i, (a, b) in enumerate(lines):
        low, high = 1, None
        for j, (c, d) in enumerate(lines):
            # a+b*h <= c+d*h minus one when the competing mode wins ties.
            bound = c - a - int(j < i)
            if b == d:
                if bound < 0:
                    break
            elif b > d:
                h = bound // (b - d)
                high = h if high is None else min(h, high)
            else:
                low = max(low, -(bound // (d - b)))
        else:
            if high is None or high >= low:
                out.append([low, high, i])
    out.sort()
    assert out[0][0] == 1 and out[-1][1] is None
    assert all(v[1] + 1 == w[0] for v, w in pairwise(out))
    return out


def resolve(raw, prev, ttl):
    paid = []
    samples = []
    for h in H:
        T = []
        for panel, row in zip(raw, prev, strict=True):
            Q = tally(panel, h, ttl)
            v = next(r for j, n, r, _ in row["expiry"] if j == h and n == ttl)
            assert Q[0][0] == row["profile"][3] * h
            assert Q[1:3] == v[:2]
            T.append(Q)
        A, B = map(combine, (T[:12], T[12:]))
        m, n = [min(range(len(X)), key=lambda i: X[i][0]) for X in (A, B)]
        samples.append(
            [
                h,
                m,
                n,
                A[m],
                B[m],
                B[n],
                B[m][0] - B[n][0],
                sum(q[m][0] < q[0][0] for q in T[12:]),
            ]
        )
        paid.append([[r[0] for r in X] for X in (A, B)])
    rows = []
    policies = []
    for p in (0, 1):
        M = [[2 * r - s, s - r] for r, s in zip(paid[0][p], paid[1][p], strict=True)]
        assert all(
            [a + h * b for a, b in M] == row[p] for h, row in zip(H, paid, strict=True)
        )
        rows.append(M)
        policies.append(envelope(M))
    return {"ttl": ttl, "samples": samples, "prices": rows, "optima": policies}


def run(times, inputs):
    live = past(54, "centroid")[2:] + past(55, "boundarydraws")
    prev = past(55, "cachegroups")[2:]
    assert len(live) == len(prev) == 24
    raw = []
    with u.imports():
        for case, row in zip(live, prev, strict=True):
            t = perf_counter()
            local = u.local(dict(case, key=case["key"].replace("-", "")))
            panel, data, base = trace(local, case)
            assert base == row["initial"] and data["visits"] == row["visits"]
            assert sha256(repr(panel).encode()).hexdigest() == row["digest"]
            # A matching key always has the same number of right continuations.
            # Its first eligible visit is also its first visit.
            for tape in panel:
                seen = {}
                for g, n, *_ in tape:
                    assert g is not None and seen.setdefault(g, n) == n
            raw.append(panel)
            times[case["key"]] = perf_counter() - t
    return {"modes": MODE, "fees": [resolve(raw, prev, t) for t in TTL]}
