"""Common multiplicative conditions on the nonzero sum and difference channels."""

from itertools import combinations
from math import gcd


def cells(n, w):
    m = len(w) - n
    x = [a >> 4 for a in w]
    z = [a & 15 for a in w]
    d = [a ^ b for a, b in zip(x, z, strict=True)]
    assert len(set(x[:n] + z[:n])) == 2 * n and len(set(x[n:] + z[n:])) == 2 * m

    def parity(a, b):
        return (a & b).bit_count() % 2

    table = {}
    for i in range(n):
        for j in range(n, n + m):
            table[i, j] = (
                parity(x[i], x[j]),
                parity(d[i], x[j]),
                parity(x[i], d[j]),
                parity(d[i], d[j]),
            )
    return d, table


def primitive(v):
    a = gcd(*v)
    if a == 0:
        return v
    if next(x for x in v if x) < 0:
        a = -a
    return tuple(x // a for x in v)


def reduction(eqs):
    rows = {}

    def reduce(w):
        for k, r in rows.items():
            if w[k]:
                w = primitive(
                    tuple(r[k] * u - w[k] * v for u, v in zip(w, r, strict=True))
                )
        return primitive(w)

    for w in eqs:
        t = reduce(w)
        if any(t):
            rows[next(i for i, v in enumerate(t) if v)] = t
    return rows, reduce


def magnitude(n, w):
    d, M = cells(n, w)
    h = len(w)

    def row(*args):
        r = [0] * (2 * h)
        for a, b in args:
            r[a] += b
        return tuple(r)

    direct = []
    seen = set()
    active = set()
    for (i, j), (_, a, b, t) in M.items():
        if t:
            active.update((i, j))
        else:
            p, q = 2 * i + a, 2 * j + b
            direct.append(row((p, 1), (q, 1)))
            seen.update((p, q))
    full = {k for k in range(h) if {2 * k, 2 * k + 1} <= seen}
    if any(i < n for i in full) and any(i >= n for i in full):
        active |= full
    values = {}
    for (i, j), (_, a, b, t) in M.items():
        if i not in active or j not in active:
            continue
        if t:
            values[i, j] = row()
        else:
            p, q = 2 * i + 1 - a, 2 * j + 1 - b
            seen.update((p, q))
            values[i, j] = row((p, 1), (q, 1))
    rect = []
    if values:
        i, j = next(iter(values))
        for (k, l), coeff in values.items():
            if k != i and l != j:
                rect.append(
                    tuple(
                        x + y - z - u
                        for x, y, z, u in zip(
                            values[i, j],
                            coeff,
                            values[i, l],
                            values[k, j],
                            strict=True,
                        )
                    )
                )
    basis, reduce = reduction(direct + rect)

    def equal(i, j):
        return i in seen and j in seen and not any(reduce(row((i, 1), (j, -1))))

    if any(equal(2 * i, 2 * i + 1) for i in range(h)):
        return "zero", len(basis)
    for i, j in combinations(range(h), 2):
        if (
            (i < n) == (j < n)
            and d[i] == d[j]
            and equal(2 * i, 2 * j)
            and equal(2 * i + 1, 2 * j + 1)
        ):
            return "copy", len(basis)
    return "possible", 2 * h - len(basis)


def signed_graph(n, w):
    _d, M = cells(n, w)
    edges = [[] for _ in range(2 * len(w))]
    for (i, j), (sign, a, b, t) in M.items():
        if not t:
            p, q = 2 * i + a, 2 * j + b
            edges[p].append((q, (-1) ** sign))
            edges[q].append((p, (-1) ** sign))
    values = {}
    dim = 0
    for v in range(len(edges)):
        if v in values:
            continue
        values[v] = (dim, 1)
        stack = [v]
        while stack:
            a = stack.pop()
            for b, s in edges[a]:
                t = values[a][1] * s
                if b in values:
                    assert values[b] == (dim, t)
                else:
                    values[b] = (dim, t)
                    stack.append(b)
        dim += 1
    assert edges[0] or edges[1]
    return values, tuple(i for i, e in enumerate(edges) if not e), dim


def equations(n, w, R, generators):
    """Polynomial scalar and complementary equations in the channel variables."""
    d, M = cells(n, w)
    h = len(w)
    values, U, dim = signed_graph(n, w)
    isolated = {values[v][0] for v in U}
    fixed = next(i for i in range(dim) if i not in isolated)
    gens = iter(generators)
    coeff = [R.one if i == fixed else next(gens) for i in range(dim)]
    from math import prod

    scale = prod(c for i, c in enumerate(coeff) if i not in isolated)

    def val(k):
        j, s = values[k]
        if k < 2 * n:
            return coeff[j] * s
        if j in isolated:
            return (scale * s) * coeff[j]
        return scale.exquo(coeff[j]) * s

    X = [val(k) for k in range(2 * h)]
    weights = [(X[2 * i] + X[2 * i + 1], X[2 * i] - X[2 * i + 1]) for i in range(h)]
    critical = [(a, b) for a, b in weights]
    T = {}
    eq = []
    anchor = None
    for (i, j), (sign, a, b, t) in M.items():
        p, q = weights[i]
        r, s = weights[j]
        value = (-1) ** sign * (
            p * (r + s * (-1) ** b) + q * (-1) ** a * (r + s * (-1) ** (t + b))
        )
        if t:
            eq.append(value - 4 * scale)
            T[i, j] = scale * (-1) ** (a + b + 1)
            anchor = i, j
        else:
            assert value == 4 * scale
            T[i, j] = X[2 * i + 1 - a] * X[2 * j + 1 - b] * (-1) ** (sign + a + b)
    if anchor is None:
        anchor = next(
            (
                ij
                for ij, v in T.items()
                if v
                and not (
                    set(range(2 * ij[0], 2 * ij[0] + 2))
                    | set(range(2 * ij[1], 2 * ij[1] + 2))
                )
                & set(U)
            ),
            None,
        )
    if anchor:
        k, l = anchor
        eq.extend(T[k, l] * T[i, j] - T[k, j] * T[i, l] for i, j in M)
    else:
        eq.extend(T[k, l] * T[i, j] - T[k, j] * T[i, l] for i, j in M for k, l in M)
    avoid = {scale}
    for a, b in critical:
        avoid.update((a, b))
    # Duplicate pair up to translation and a simultaneous change of sign.
    forbid = []
    for i, j in combinations(range(h), 2):
        if (i < n) == (j < n) and d[i] == d[j]:
            for o in (1, -1):
                for p in (1, -1):
                    forbid.append(
                        (X[2 * i] - X[2 * j] * o, X[2 * i + 1] - X[2 * j + 1] * p)
                    )
    return eq, avoid, forbid, weights, scale, anchor


def signed_panels(edges, weights, pivots, opposite):
    from ._singlecell import sign

    G, F, Z = [], [], []
    for i in edges:
        p, q = weights[i]
        x, z = divmod(opposite[i], 16)
        G.append([p * sign(x, y) + q * sign(z, y) for y in range(16)])
        F.append([q * sign(x, y) - p * sign(z, y) for y in range(16)])
        v, t = weights[pivots[1]]
        a, b = divmod(opposite[pivots[1]], 16)
        Z.append(t * F[-1][a] - v * F[-1][b])
    l = list(edges).index(pivots[0])
    V = [
        [a - b for a, b in zip(g, G[l], strict=True)] for i, g in enumerate(G) if i != l
    ]
    W = [
        [Z[l] * a - Z[i] * b for a, b in zip(f, F[l], strict=True)]
        for i, f in enumerate(F)
        if i != l
    ]
    return V, W, G[l]


def scalar_test(Y, V, W, r, nz):
    from ._singlecell import cross, independent

    V = [[v[y] for y in Y] for v in V]
    W = [[v[y] for y in Y] for v in W]
    q = next((w for w in W if any(map(nz, w))), None)
    if q is None:
        if len(Y) == 2:
            q = next(((b, -a) for a, b in V if nz(a) or nz(b)), None)
        else:
            assert len(Y) == 3
            q = next(
                (
                    v
                    for a, b in combinations(V, 2)
                    for v in (cross(a, b),)
                    if any(map(nz, v))
                ),
                None,
            )
    if q is None:
        if not any(nz(r[y]) for y in Y):
            return False
        return not any(sum(map(nz, v)) == 1 for v in V)
    return (
        all(map(nz, q))
        and nz(sum(r[y] * v for y, v in zip(Y, q, strict=True)))
        and not any(nz(sum(a * b for a, b in zip(q, w, strict=True))) for w in V)
        and not any(independent(w, q, nz) for w in W)
    )


def supplement(w):
    from ._singlecell import Exceptions, R, c

    eq, avoid, _, weights, _, anchor = equations(4, w, R, [c])
    assert not any(eq) and anchor

    def at(p, x):
        return sum(int(a) * x**j for (j,), a in p.items())

    def tests(x, nz):
        W = weights if x is None else [tuple(at(p, x) for p in t) for t in weights]
        result = []
        for i in range(2):
            V, F, G = signed_panels(range(4 * i, 4 * i + 4), W, anchor[:: 1 - 2 * i], w)
            left = sorted(
                set(range(16))
                - {v for u in w[4 - 4 * i : 8 - 4 * i] for v in divmod(u, 16)}
            )
            result.append(
                [
                    Y
                    for k in (2, 3)
                    for Y in combinations(left, k)
                    if scalar_test(Y, V, F, G, nz)
                ]
            )
        return result

    e = Exceptions()
    generic = tests(None, e)
    return {
        "generic": generic,
        "exceptions": [
            (x, tests(x, bool))
            for x in sorted(e.special)
            if all(at(p, x) for p in avoid)
        ],
    }
