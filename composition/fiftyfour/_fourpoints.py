"""Generate all coupled two-pair frame choices from projective points."""

from collections import Counter
from itertools import combinations, product
from math import comb

from .framepairs import action


def chi(x, p):
    return int(pow(x % p, (p - 1) // 2, p) == 1) - int(
        pow(x % p, (p - 1) // 2, p) == p - 1
    )


def choices(p, kind, r=None):
    """Normalized counts per orientation of two axes, without choosing the full point."""
    N = p - 1
    if kind == "translation":
        return comb(p, 2) * ((p - 1) // 2 - 2) + p
    squares = N * (N - 1 - chi(r, p)) // 4
    return N * (N - 1) * (N - 4) // 4 - squares + N


def three_orbits(n, k):
    return sum(comb(k, i) * comb(n, 3 - i) * 2 ** (3 - i) for i in range(4))


def quadruples(p, kind, r=None):
    if kind == "translation":
        numerator = p * three_orbits((p - 3) // 2, 1)
    else:
        f = 1 + chi(r, p)
        numerator = (p - 1) * three_orbits((p - 3 - f) // 2, f)
    assert numerator % 4 == 0
    return numerator // 4


def swapped(p, L):
    """Both of the full points interchanged. L fixed complement points."""
    eta = chi(-1, p) * (L - 1)
    s = p - 1 - L
    cross = ((1 + eta) ** 2 - s) // 2
    total = comb(s, 2) * (p - L - 8) - eta * cross + 5 * s - 2 * (1 + eta)
    assert total % 2 == 0
    pieces = total // 2, L * s * (s - 2), L // 2 * (p - 3)
    assert min(pieces) >= 0
    return sum(pieces)


def counts(p, R):
    s = action(R, p)
    n = comb(p + 1, 3)
    L = sum(x == y for x, y in enumerate(s))
    if L == p + 1:
        return {"coordinate": n * n, "basis": n * (n - 1) * (comb(p + 1, 2) - 1)}
    assert p > 2 and L <= 2
    z = sum(y != x and s[y] == x for x, y in enumerate(s)) // 2
    base = (p - 1) * (p - 3)
    out = {
        "coordinate": n * n,
        "axis2": 2 * (p - 1) * (int(L == 2) * base + z * (base + L)),
        "mixed2": (p - 1) * z * swapped(p, L) if z else 0,
    }
    if L:
        if L == 2:
            a, b, c, d = R
            assert b == c == 0 and d == 1
            r = a
            kind = "diagonal"
        else:
            assert tuple(R) == (1, 1, 0, 1)
            kind = "translation"
            r = None
        h = choices(p, kind, r)
        out["axis1"] = 2 * (p - 1) * L * h
        out["mixed2"] += (p - 1) * int(L == 2) * h
        out["mixed1"] = (p - 1) * L * quadruples(p, kind, r)
    return {k: v for k, v in out.items() if v}


def products(p, R):
    """Table of required mixed products. None is forbidden, zero is free."""

    def vector(v):
        return (v, 1) if v < p else (1, 0)

    a, b, c, d = R
    Z = {}
    for i, j in product(range(p + 1), repeat=2):
        f, g = vector(i)
        u, v = vector(j)
        D1 = (u * g - v * f) % p
        D2 = (u * (c * f + d * g) - v * (a * f + b * g)) % p
        if bool(D1) != bool(D2):
            Z[i, j] = None
        else:
            Z[i, j] = (-D2 * pow(D1, -1, p)) % p if D1 else 0
    return Z


def lines(p, table, X, Y, skip=None):
    """All scalar factorizations on a small bipartite graph, first A slope one."""
    k = len(X)
    links = [[] for _ in range(k + len(Y))]
    for i, x in enumerate(X):
        for j, y in enumerate(Y):
            if skip and skip[x] == y:
                continue
            val = table[x, y]
            if val is None:
                return
            if val:
                links[i].append((k + j, val))
                links[k + j].append((i, val))

    def fill(a):
        if 0 not in a:
            yield dict(zip(X, a[:k], strict=True)), dict(zip(Y, a[k:], strict=True))
            return
        i = a.index(0)
        for t in range(1, p) if i else (1,):
            b = a.copy()
            b[i] = t
            Q = [i]
            while Q:
                v = Q.pop()
                for w, z in links[v]:
                    y = z * pow(b[v], -1, p) % p
                    if b[w] == 0:
                        b[w] = y
                        Q.append(w)
                    elif b[w] != y:
                        break
                else:
                    continue
                break
            else:
                yield from fill(b)

    yield from fill([0] * len(links))


def code(p, F, M, L, B=None):
    # F are full coordinates, L mixed, M pure with common axis B.
    row = [p + 2] * (p + 1)
    for i in F:
        row[i] = p + 1
    for i in M:
        row[i] = B
    for i, z in L.items():
        row[i] = z
    return tuple(row)


def predicted(p, R):
    """In coordinates where the single full point is infinity."""
    r, s, c, d = R
    assert (c, d) == (0, 1)
    field = range(p)
    if r == 1:
        assert s == 1
        for X in combinations(field, 4):
            b = (1 + sum(X)) * pow(2, -1, p) % p
            yield {x: (b - x) % p for x in X}, b
    else:
        assert s == 0
        roots = {}
        for i in range(1, p):
            roots.setdefault(i * i % p, []).append(i)
        for X in combinations(range(1, p), 4):
            for z in roots.get(r * X[0] * X[1] * X[2] * X[3] % p, []):
                yield {x: z * pow(x, -1, p) % p for x in X}, z


def normalize(p, A, C):
    # A and C slopes are reciprocal under a change of the two anchor scales.
    u = next(i for i in A if 0 < i < p)

    def shift(E, s):
        return tuple(v * s % p if 0 < v < p else v for v in E)

    return shift(A, pow(u, -1, p)), shift(C, u)


def four(p, R, J, F, table):
    # A second full-point choice for diagonal R is conjugate by x -> 1/x.
    L = list(range(p + 1))
    other = F == (0,)
    if other:
        L = [p] + [pow(i, -1, p) for i in range(1, p)] + [0]
        R = (pow(R[0], -1, p), 0, 0, 1)
    for relation, z in predicted(p, R):
        match = {L[i]: L[j] for i, j in relation.items()}
        X, Y = sorted(match), sorted(match.values())
        if any(y in (x, J[x]) for x, y in product(X, Y) if match[x] != y):
            continue
        [(A, C)] = list(lines(p, table, X, Y, match))
        assert all(table[x, y] != A[x] * C[y] % p for x, y in match.items())
        yield (code(p, F, [], A), code(p, F, [], C)), (F, z, sorted(match.items()))


def generate(p, R):
    """All noncoordinate solutions for different full labels modulo rescaling."""
    sig = action(R, p)
    table = products(p, R)
    f = {}
    witness = None
    for size in (1, 2):
        for F in combinations(range(p + 1), size):
            if set(F) != {sig[i] for i in F}:
                continue
            free = sorted(set(range(p + 1)) - set(F))
            sub = list(combinations(free, 3 - size))
            for P, M in product(sub, repeat=2):
                U = list(map(sig.__getitem__, M))
                # e0-pure at P, e1-pure at sigma M.
                if not set(P) & (set(M) | set(U)):
                    for a, c in lines(p, table, M, P):
                        pair = (code(p, F, P, a, p), code(p, F, U, c, 0))
                        assert pair not in f
                        f[pair] = f"axis{size}"
                # e1-pure at P, e0-pure at M.
                B = sorted(sig[i] for i in P)
                if not set(M) & (set(P) | set(B)):
                    for a, c in lines(p, table, M, B):
                        pair = (code(p, F, P, a, 0), code(p, F, M, c, p))
                        assert pair not in f
                        f[pair] = f"axis{size}"
            if size == 2:
                for X, Y in product(combinations(free, 2), repeat=2):
                    for a, c in lines(p, table, X, Y):
                        if len(set(a.values())) == 2 and len(set(c.values())) == 2:
                            pair = (code(p, F, [], a), code(p, F, [], c))
                            assert pair not in f
                            f[pair] = "mixed2"
            else:
                for pair, summary in four(p, R, sig, F, table):
                    assert pair not in f
                    f[pair] = "mixed1"
                    if witness is None:
                        witness = summary
    assert all(normalize(p, *k) == k for k in f)
    expected = counts(p, R)
    del expected["coordinate"]
    assert {k: (p - 1) * v for k, v in Counter(f.values()).items()} == expected, (
        p,
        R,
        Counter(f.values()),
        expected,
    )
    return f, witness
