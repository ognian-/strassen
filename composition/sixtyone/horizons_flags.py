"""One bit on two passed ranks, then two bits on individual passed ranks."""

from functools import lru_cache
from itertools import product

from ..fiftynine.tariff import BASE, M, old
from .horizons import emit


def relax(literal=False):
    data = old(56, "rankflag")["masses"]
    orbits = old(58, "horizons")["flags"]["relaxed"]
    ok = [all(x) for x, w in data]
    vals = [[x[j] for x, w in data] for j in range(7)]
    weights = [w for x, w in data]
    full = (1 << len(data)) - 1
    cells = [
        [sum(1 << i for i, x in enumerate(v) if x == k) for k in range(5)] for v in vals
    ]
    passes = [full ^ r[0] for r in cells]
    accept = sum(1 << i for i, t in enumerate(ok) if t)

    @lru_cache(None)
    def mass(h):
        return sum(weights[i] for i in small(h))

    @lru_cache(None)
    def arrive(s):
        return min(
            (arrive(s ^ 1 << i) + mass(support(s ^ 1 << i)) for i in small(s)),
            default=0,
        )

    @lru_cache(None)
    def support(s):
        h = full
        for i in small(s):
            h &= passes[i]
        return h

    @lru_cache(None)
    def forced(S):
        return not (S & accept) or not (S & ~accept)

    def price(S, h, n):
        if forced(h):
            return [(0, 0)]
        p = []
        if S.bit_count() == 5:
            p = [(0, mass(h))]
        else:
            for j in small(127 ^ S):
                p.extend((x, y + mass(h)) for x, y in rec(S | 1 << j, h & passes[j], n))
        if n > 0:
            for j in small(S):
                options = [cells[j][1:]]
                if literal:
                    filters = [
                        sum(cells[j][i + 1] for i in small(q)) for q in range(1, 8)
                    ]
                    options = [(f, full ^ f) for f in filters if f & h and h & ~f]
                for opt in options:
                    q = [(mass(h), 0)]
                    for m in opt:
                        if not h & m:
                            continue
                        r = rec(S, h & m, n - 1)
                        q = prune((a + c, b + d) for (a, b), (c, d) in product(q, r))
                    p.extend(q)
        return prune(p)

    rec = lru_cache(None)(price)
    out = []
    for A, T, _ in orbits:
        if literal and (A != [1, 2, 4, 7] or T != [1, 2]):
            continue
        S = sum(1 << (i - 1) for i in A)
        h = support(S)
        g = [h]
        for j in T:
            g = [v & m for v in g for m in cells[j - 1] if v & m]
        q = [(0, 0)]
        for v in g:
            q = prune((a + c, b + d) for (a, b), (c, d) in product(q, rec(S, v, 2)))

        def gap(e, q=q, h=h, S=S):
            b, c, a = e
            return (
                c * M * (arrive(S) - BASE)
                + a * mass(h)
                + min(M * (b * x + c * y) for x, y in q)
            )

        out.append([A, T, len(g), [gap(e) for e in ENDS]])
    return out


def small(h):
    while h:
        x = h & -h
        h ^= x
        yield x.bit_length() - 1


def prune(q):
    p = []
    for a, b in sorted(set(q)):
        if p and (p[-1][0] == a or p[-1][1] <= b):
            continue
        while len(p) > 1:
            x, y = p[-2]
            c, d = p[-1]
            if (y - d) * (a - c) > (c - x) * (d - b):
                break
            p.pop()
        p.append((a, b))
    return p


ENDS = ((0, 1, 19873), (49, 1795, 15169 * 1795 - 177200 * 49), (61, 2215, 10289 * 2215))


def binary(T, base):
    import numpy as np

    # Rank tuple on all five already passed sites. Optional ordinary probe
    # costs one and completely decides every impure node.
    X = np.array([v[:5] for v, w in base], int) - 1
    W = np.array([w for v, w in base], np.int64)
    rejected = np.array([not all(v) for v, w in base])
    assert {tuple(row) for row in X[rejected]} <= {tuple(row) for row in X[~rejected]}
    J = 4 * X[:, T[0] - 1] + X[:, T[1] - 1]
    massmask = np.arange(65536)

    def table(f):
        p = np.bincount(J[f], weights=W[f], minlength=16).astype(np.int32)
        a = np.zeros(65536, np.int32)
        for i, k in enumerate(p):
            z = 1 << i
            a[z : 2 * z] = a[:z] + k
        return a

    def branch(f):
        w = table(f)
        free = np.zeros_like(w)
        for j in range(5):
            q = np.zeros_like(w)
            for x in range(4):
                sel = f & (X[:, j] == x)
                if not sel.any():
                    continue
                veto = sum(1 << int(i) for i in set(J[sel & rejected]))
                q += np.where(massmask & veto, 0, table(sel))
            np.maximum(free, q, out=free)
        r = sum(1 << int(i) for i in set(J[f & rejected]))
        impure = massmask & r != 0
        return w * impure, free * impure

    w, _ = branch(np.ones(len(W), bool))
    bills = np.array([w * c for b, c, a in ENDS], dtype=np.int64)
    cuts = np.zeros_like(bills)
    for j, k in product(range(5), range(1, 8)):
        f = (k >> X[:, j]) & 1 != 0
        l, u = branch(f)
        r, v = branch(~f)
        for i, (b, c, a) in enumerate(ENDS):
            # Third flag is optional on either child.
            z = (
                b * w
                + c * (l + r)
                - np.maximum(0, c * u - b * l)
                - np.maximum(0, c * v - b * r)
            )
            nz = z < bills[i]
            cuts[i, nz] = j * 8 + k
            bills[i] = np.minimum(bills[i], z)
    out = []
    for i, (_, c, a) in enumerate(ENDS):
        v = bills[i] + bills[i, ::-1]
        j = int(np.argmin(v))
        out.append([int(v[j]) - c * M + a, j, int(cuts[i, j]), int(cuts[i, 65535 - j])])
    return [T, out]


def run():
    data = old(56, "rankflag")["masses"]
    full = relax()
    qualifying = [(A, T) for A, T, n, q in full if len(A) < 5 and min(q) <= 0]
    base = [(v, w) for v, w in data if all(v[:5])]
    return {
        "ends": ENDS,
        "relaxations": full,
        "questions": [binary(T, base) for T in [(1, 2), (2, 3), (2, 4)]],
        "other": qualifying,
        "literal": relax(True),
    }


if __name__ == "__main__":
    emit(run)
