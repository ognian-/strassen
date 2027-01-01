"""Four live terms and the exact boundary of disjoint cyclic adjustments."""

from collections import Counter
from itertools import combinations, permutations, product
from math import factorial, prod

import numpy as np

from ..sixtyfour.scroll import (
    P,
    V,
    compositions,
    failure,
    last_pair,
    reject,
    remain,
    two,
)
from ._write import emit


def active(d):
    x = compositions(d)
    shift = x[:, 0] * 7 % 33
    b = (x[:, 1:5] - shift[:, None] * V[1][1:5]) % 33
    key = b @ np.array([33**i for i in range(4)], dtype=np.int32)
    best = np.ones(len(x), bool)
    for r in range(1, 5):
        y = np.roll(x[:, :5], -r, axis=1)
        h = y[:, 0] * 7 % 33
        b = (y[:, 1:5] - h[:, None] * V[1][1:5]) % 33
        code = b @ np.array([33**i for i in range(4)], dtype=np.int32)
        best &= key <= code
    x = x[best]
    key = key[best]
    ix = np.argsort(key, kind="stable")
    x = x[ix]
    key = key[ix]
    count = np.diff(np.r_[0, np.flatnonzero(key[1:] != key[:-1]) + 1, len(key)])
    start = np.cumsum(count) - count

    def row(a):
        s = a[0] * 7
        return {
            (s + t) % 33: t
            for t, v in V.items()
            if all(i + j <= 32 for i, j in zip(a, v))
        }

    good = []
    pairs = []
    s = x[:, 0].astype(np.int64) * 7 % 33
    g = np.array(
        [
            [sum(1 << t for t, v in V.items() if v[j] + k <= 32) for k in range(d + 1)]
            for j in range(6)
        ],
        dtype=np.int64,
    )
    mask = np.bitwise_and.reduce([g[j, x[:, j]] for j in range(6)])
    mask = ((mask << s) | (mask >> (33 - s))) & ((1 << 33) - 1)
    for n in range(2, max(count) + 1):
        u = start[count == n]
        for i, j in combinations(range(n), 2):
            hit = u[(mask[u + i] > 0) & (mask[u + i] == mask[u + j])]
            pairs.extend(x[np.column_stack((hit + i, hit + j))].tolist())
    for u, n in zip(start[count >= 4], count[count >= 4]):
        for p in combinations(x[u : u + n].tolist(), 4):
            rows = [row(a) for a in p]
            if all(rows):
                m = [[r.get(k, 0) for r in rows] for k in sorted(set().union(*rows))]
                if min(sum(bool(e) for e in l) for l in m) > 1:
                    good.append((p, m))
    return good, pairs


def det(m):
    d = Counter()
    for pi in permutations(range(len(m))):
        v = tuple(sorted(m[i][j] for i, j in enumerate(pi)))
        if not v[0]:
            continue
        d[v] += (-1) ** sum(a > b for h, a in enumerate(pi) for b in pi[h + 1 :])
    return [(q, t) for t, q in d.items() if q]


def read4(x, n):
    r = {}
    for c in product(range(n + 1), repeat=4):
        if sum(c) != n:
            continue
        for t, v in V.items():
            raw = [u + sum(a * b for a, b in zip(w, c)) for u, w in zip(v, zip(*x))]
            l = [a // 33 for a in raw]
            if sum(l) >= n:
                continue
            l[0] += n - 1 - sum(l)
            m = (
                factorial(n)
                // prod(factorial(b) for b in c)
                * prod(33 * r - i for i, j in zip(v, l) for r in range(1, j + 1))
            )
            r.setdefault(tuple(b % 33 for b in raw), []).append((c, t, m))
    return list(r.values())


def evaluate(row, w):
    out = Counter()
    for c, t, m in row:
        for factors in product(*(a for a, n in zip(w, c) for _ in range(n))):
            out[tuple(sorted((t,) + sum((y for x, y in factors), ())))] += m * prod(
                x for x, y in factors
            )
    return [(v, x) for x, v in out.items() if v]


def analyze(p, m):
    H = set(range(10))
    for a in combinations(m, 4):
        d = det(a)
        if reject(d):
            return "rank4"
        H &= remain(d)
        if not H:
            return "res4"
    for a in combinations(m, 3):
        wt = [det([r[:i] + r[i + 1 :] for r in a]) for i in range(4)]
        if not any(w and reject(w) for w in wt):
            continue
        if not all(wt):
            return "rank3"
        w = [[(k * (-1) ** i, t) for k, t in v] for i, v in enumerate(wt)]
        for n in range(1, 5):
            for row in read4(p, n):
                d = evaluate(row, w)
                if reject(d):
                    return "active3", n
                H &= remain(d)
                if not H:
                    return "res3", n
    raise AssertionError((p, m))


def pair(x, y):
    base = two(x, y, 1)
    i, j = next(iter(base.values()))[1][1], next(iter(base.values()))[0][1]
    if any(
        (P[q] - P[t], (q % 3 == 1) - (t % 3 == 1))
        != (P[j] - P[i], (j % 3 == 1) - (i % 3 == 1))
        for (_, q, _), (_, t, _) in base.values()
    ):
        return None
    n, *_ = failure(x, y, i, j)
    if n == 2:
        return None
    if not n:
        n = last_pair(i, j, x, y)[4]
    assert 3 <= n <= 5
    return (x, y, n)


def run():
    data = []
    for d in range(34, 38):
        good, pairs = active(d)
        checks = [[p, m, analyze(p, m)] for p, m in good]
        ps = [v for x, y in pairs if (v := pair(x, y)) is not None]
        for x, y, n in ps:
            for u, v, o in ps:
                for j in range(5):
                    z = u[j:5] + u[:j] + u[5:]

                    def same(k, x=x, z=z):
                        return all(
                            (a - b - 7 * (x[0] - z[0]) * l) % k == 0
                            for a, b, l in zip(x, z, V[1])
                        )

                    assert same(33) or not same(11)
        data.append([d, len(pairs), checks, ps])
    assert [len(row[2]) for row in data] == [0, 0, 0, 5]
    assert [len(row[3]) for row in data] == [0, 0, 0, 7]
    x = (21, 6, 0, 0, 0, 11)
    y = (0, 0, 3, 15, 9, 11)
    p = [x, y, x[2:5] + x[:2] + x[5:], y[2:5] + y[:2] + y[5:]]
    first = read4(p, 1)
    assert len(first) == 2 and all(len(g) == 2 for g in first)
    for g in first:
        assert len({tuple(sorted(V[t])) for c, t, m in g}) == 1
    assert all(not read4(p, n) for n in range(2, 13))
    adj = []
    for d in range(1, 18):
        x = [32, 0, 0, d - 1, 2, 0] if d <= 2 else [31, d - 2, 0, 0, 4, 0]
        y = [0, 0, 0, 2 + d - 1, 32, 0] if d <= 2 else [0, 0, 0, 6 + d - 3, 30, 0]
        n = 5 if d <= 2 else 2
        h = tuple(
            32 - (s + u * x0 + (n - u) * y0) % 33
            for s, x0, y0, u in zip(V[7], x, y, [2 if d <= 2 else 1] * 6)
        )
        assert not two(x, y, 1)
        assert len(two(x, y, n)[h]) == 1
        adj.append([d, x, y, n, h])
    return {"lower": data, "four": p, "first": first, "adjacent": adj}


if __name__ == "__main__":
    emit(run)
