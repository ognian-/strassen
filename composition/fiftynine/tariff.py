"""One joint rank bit then one ordinary bit at independently chosen fees."""

from functools import lru_cache
from itertools import product

from .addressjets import old

M = 187489
Q = 10289
BASE = 71823655907
ENDPOINTS = ((0, 1, 15169), (61, 2215, 10289))


def front():
    data = old(56, "rankflag")["masses"]
    old_orbits = old(58, "horizons")["flags"]["relaxed"]
    ok = [all(x) for x, w in data]

    def mask(s):
        return sum(1 << (j - 1) for j in s)

    maps = [(sum(1 << j for j, z in enumerate(x) if z), w) for x, w in data]
    masses = [sum(w for p, w in maps if p & s == s) for s in range(128)]

    @lru_cache(None)
    def before(s):
        return min(
            (before(s ^ 1 << i) + masses[s ^ 1 << i] for i in range(7) if s >> i & 1),
            default=0,
        )

    def partition(r, t):
        out = {}
        for i in r:
            out.setdefault(data[i][0][t - 1], []).append(i)
        return tuple(tuple(v) for v in out.values())

    def mass(r):
        return sum(data[i][1] for i in r)

    def pure(r):
        return not r or all(ok[i] == ok[r[0]] for i in r)

    def relaxed(S, T, b, c):
        @lru_cache(None)
        def price(s, r, buy):
            if pure(r):
                return 0
            v = mass(r)
            h = c * v + min(
                price(s | 1 << j, tuple(i for i in r if maps[i][0] >> j & 1), buy)
                for j in range(7)
                if not s >> j & 1
            )
            if buy:
                h = min(
                    h,
                    b * v
                    + min(
                        sum(price(s, q, False) for q in partition(r, j + 1))
                        for j in range(7)
                        if s >> j & 1
                    ),
                )
            return h

        r = [tuple(i for i, (p, w) in enumerate(maps) if p & S == S)]
        for t in T:
            r = [g for v in r for g in partition(v, t)]
        return sum(price(S, g, True) for g in r)

    S5 = (1, 2, 3, 4, 5)
    R5 = [i for i, (p, w) in enumerate(maps) if p & 31 == 31]
    assert before(31) == BASE - M and mass(R5) == M
    assert all(bool(maps[i][0] >> j & 1) == ok[i] for i in R5 for j in (5, 6))

    def event(P):
        r = [i for i in R5 if any(data[i][0][j - 1] == 1 for j in P)]
        assert all(ok[i] for i in r)
        return mass(r)

    assert (event((2, 3)), event((2, 3, 4))) == (Q, 15169)

    def binary(T, b, c):
        # One more ordinary probe always suffices after five passes.
        # For each plan record its price in each possible first rank cell.
        groups = {}
        for i in R5:
            x, w = data[i]
            groups.setdefault((x[T[0] - 1], x[T[1] - 1]), []).append(i)
        big = 10**14
        menus = []

        def charges(v, g):
            return (big if g else 0, big if v != g else 0, c * v)

        for t in S5:
            A = []
            for r in groups.values():
                v = [0] * 4
                g = [0] * 4
                for i in r:
                    s, w = data[i]
                    v[s[t - 1] - 1] += w
                    g[s[t - 1] - 1] += w * ok[i]
                h = sum(v)
                good = sum(g)
                C = list(charges(h, good))
                for choose in range(1, 8):
                    p = sum(z for j, z in enumerate(v) if choose >> j & 1)
                    q = sum(z for j, z in enumerate(g) if choose >> j & 1)
                    C.extend(
                        min(big, b * h + u + y)
                        for u, y in product(charges(p, q), charges(h - p, good - q))
                    )
                A.append(C)
            menus += list(zip(*A))
        options = sorted(set(menus), key=sum)
        selected = []
        for a in options:
            if not any(all(i <= j for i, j in zip(x, a)) for x in selected):
                selected.append(a)
        return min(sum(map(min, x, y)) for x in selected for y in selected)

    record = []
    for b, c, a in ENDPOINTS:
        # A total bill is scaled by c*M, a first use by a*c, second by b*M.
        rows = []
        for S, T, deficit in old_orbits:
            s = mask(S)
            n = masses[s]
            crude = c * deficit + ((a - 2 * Q) * c + b * M) * n
            if crude > 0 and len(S) != 5:
                rows.append([S, T, crude])
                continue
            full = (before(s) - BASE) * M * c + a * c * n + M * relaxed(s, T, b, c)
            bits = None
            if len(S) == 5 and len(T) == 2:
                bits = (before(s) - BASE) * M * c + a * c * n + M * binary(T, b, c)
            rows.append([S, T, crude, full, bits])
        record.append([b, c, a, rows])
    return record


def tags():
    # Blocks are (degree of irreducible, exponent, primary index).
    A = [
        [(1, 2, 0)] * 3,
        [(1, 2, i) for i in range(3)],
        [(2, 1, 0)] * 3,
        [(1, 2, 0)] * 2 + [(1, 1, 0)] * 2,
        [(1, 1, 0)] * 6,
    ]
    data = []
    for parts in A:
        k = sum(d * e for d, e, i in parts)
        m = max(
            [sum(t == i and (d > 1 or e > 1) for d, e, t in parts) for i in range(3)]
        )
        data.append([parts, k, m, 7 * k + 4 * m])
    return data


def run(times=None, inputs=None):
    return {"front": front(), "tags": tags()}
