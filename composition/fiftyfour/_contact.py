"""Positive dependencies on triangle contacts and on tied readings."""

from gmpy2 import mpq as Q
from gmpy2 import mpz as Z

from ._takeover import bank, coefficient, dot, order, score, upper, vertices


def loggrad(f, u):
    v = dot(f, u)
    assert v
    return (Q(f[1] * u[0], v), Q(f[2] * u[0], v))


def minus(a, b):
    return tuple(x - y for x, y in zip(a, b, strict=True))


def cross(a, b):
    return a[0] * b[1] - a[1] * b[0]


def coefficients(rows):
    assert len(rows) == 3
    d = [cross(rows[i - 2], rows[i - 1]) for i in range(3)]
    h = sum(d)
    assert h and all(v * h >= 0 for v in d), d
    l = [v / h for v in d]
    assert all(
        not sum(a[j] * t for a, t in zip(rows, l, strict=True)) for j in range(2)
    )
    # Every positive cofactor gives a literal improving direction if
    # that constraint alone is removed. Retain the other two strictly.
    for i, x in enumerate(l):
        g, b = rows[i - 2], rows[i - 1]
        if x:
            v = (Q(g[1] - b[1], d[i]), Q(b[0] - g[0], d[i]))
            assert dot2(g, v) == dot2(b, v) == -1 and dot2(rows[i], v) > 0
        else:
            assert dot2(g, b) < 0
    return l


def dot2(a, b):
    return sum(i * j for i, j in zip(a, b, strict=True))


def old_gradient(q):
    K, A, _ = bank()
    u = tuple(Z(v) for v in q["point"])
    top = K[8]
    assert abs(dot(top, u)) == order(u, 1)
    g = [minus(loggrad((K + A)[i + 18], u), loggrad(top, u)) for i in q["tied"]]
    l = coefficients(g)
    assert min(l) > 0
    return l


def support(u, r, t):
    # Return gradients in the same order on every leg of the t path.
    # None denotes the limit t to infinity.
    K, A, _ = bank()
    f = A[r]
    w, x, y = u
    p = order(u, 4)
    ties = [i for i, f0 in enumerate(K) if abs(dot(f0, u)) == p]
    assert sum(abs(dot(h, u)) > p for h in K) == 3 and x != y and dot(f, u)
    terms = [loggrad(K[i], u) for i in ties]
    B = []
    if x == 0:
        B.append((-1, 0))
    if x == w:
        B.append((1, 0))
    if y == 0:
        B.append((0, -1))
    if y == w:
        B.append((0, 1))
    names = [v - 18 for v in ties] + [
        "xy"[int(b != 0)] + str(int(max(a, b) == 1)) for a, b in B
    ]
    slope = (0, -K[8][0], K[8][0])
    if t is None:
        assert x > y
        d = loggrad(slope, u)
    else:
        g = [
            (a if dot(f, u) > 0 else -a) + (t * b if x > y else 0)
            for a, b in zip(f, slope, strict=True)
        ]
        assert dot(g, u) == score(f, u, t)
        d = loggrad(g, u)
    rows = [minus(v, d) for v in terms] + [tuple(map(Q, h)) for h in B]
    return coefficients(rows), names, rows


def marks(l):
    return [int(u * 10**20) for u in l]


def legs(r, arch):
    V = vertices(4)
    f = bank()[1][r]
    E = upper([coefficient(f, u, 4) for u in V])
    assert [i for t, i in E] == [v[0] for v in arch]
    outputs = []
    for h, (t, i) in enumerate(E):
        stop = E[h + 1][0] if h + 1 < len(E) else None
        m = (t + stop) / 2 if stop else t + 1
        mid, names, H = support(V[i], r, m)
        assert all(mid)
        events = []
        for delta, a in ((0, t), (1, stop)):
            c, _, G = support(V[i], r, a)
            assert all(
                cross(G[p - 2], G[p - 1]) * cross(H[p - 2], H[p - 1]) >= 0
                for p in range(3)
            )
            zeros = [q for q, w in enumerate(c) if not w]
            assert len(zeros) <= 1
            if a is not None and a:
                nxt = h + delta
                whole = arch[nxt][-1][0][0]
                assert bool(zeros) == bool(whole), (r, h, i, delta, whole, zeros)
                if whole:
                    u = V[i]
                    v = V[E[nxt - 1 + delta][1]]
                    line = minus(
                        [Q(v[x], v[0]) for x in (1, 2)], [Q(u[x], u[0]) for x in (1, 2)]
                    )
                    slopes = [dot2(q, line) for q in G]
                    assert [x for x, w in enumerate(slopes) if w < 0] == zeros and max(
                        slopes
                    ) == 0
            elif a == 0:
                assert not zeros
            events.append([zeros, marks(c)])
        outputs.append([i, names, marks(mid), events])
    return outputs
