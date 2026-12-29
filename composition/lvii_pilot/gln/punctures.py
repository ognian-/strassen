"""How many nilpotent directions can impose independent congruences?"""

from itertools import combinations
from math import gcd, inf

from . import legendre
from .legendre import check_punctures


def old_panel(root):
    return legendre.old_panel(root)


def ordp(n, p):
    if n == 0:
        return inf
    j = 0
    while n % p == 0:
        n //= p
        j += 1
    return j


def wedge(x, y):
    return x[0] * y[1] - x[1] * y[0]


def rows(directions, p):
    """Eliminate a least-divisible anchor, all precisions at once."""
    h = min(x[2] for x in directions)
    i = next(i for i, d in enumerate(directions) if d[2] == h)
    u, v, _, q = directions[i]
    n = pow(u, -1, abs(v)) if v else u
    m = (u * n - 1) // v if v else 0
    assert u * n - v * m == 1
    R = []
    for j, (a, b, r, t) in enumerate(directions):
        assert gcd(a, b) == 1 and t % p and h >= 0
        x = n * a - m * b
        y = u * b - v * a
        for A, B in [
            ((t - 1) * x * y, t * y * y),
            ((q - t) * x * x, -(1 + t) * x * y),
            ((t * q - 1) * y * y, 0),
            (q * (1 - t) * x * y, -y * y),
        ]:
            if A or B:
                R.append((A * p ** (r - h), B * p ** (r - h), j))
    return i, R


def compress(directions, p):
    i, R = rows(directions, p)
    ids = [i]
    if R:
        U = min(R, key=lambda w: min(ordp(w[0], p), ordp(w[1], p)))
        W = min(R, key=lambda w: ordp(wedge(U, w), p))
        ids.append(U[2])
        if wedge(U, W):
            ids.append(W[2])
            for w in R:
                assert ordp(wedge(w, W), p) >= ordp(wedge(U, W), p)
        else:
            assert not any(wedge(U, w) for w in R)
    return list(dict.fromkeys(ids))


def inventory(directions, p, k):
    assert directions and p >= 2 and k >= 1
    i, R = rows(directions, p)
    L = max(0, k - directions[i][2])
    if not L:
        return {
            "all": p ** (4 * k),
            "invertible": (p * p - 1) * (p * p - p) * p ** (4 * k - 4),
            "minimum": 0,
            "profile": [0] * 4,
        }
    x, y = [min((ordp(w[j], p) for w in R), default=inf) for j in (0, 1)]
    ma, mb = max(0, L - x), max(0, L - y)
    v = min(x, y)
    cost = max(ma, mb)
    if v != inf:
        u = min((ordp(wedge(V, W), p) for V, W in combinations(R, 2)), default=inf)
        cost += max(0, L + v - u)
    s, t = cost - mb, cost - ma
    assert 0 <= s <= L and 0 <= t <= L
    total = p ** (4 * (k - L) + 2 * L - cost)
    return {
        "all": total,
        "invertible": 0 if s else total // p * (p - 1),
        "minimum": min(2 * s, L + min(s, t)),
        "profile": [L, cost, s, t],
    }


def geometry(pts, q, p):
    """Last possible depth when all directions have the same coefficient."""
    assert q > 1 and q % p
    A, B = min(combinations(pts, 2), key=lambda t: ordp(wedge(*t), p))
    r = ordp(wedge(A, B), p)
    D = min(max(ordp(wedge(A, v), p), ordp(wedge(B, v), p)) for v in pts)
    a = ordp(q - 1, p)
    b = ordp(q + 1, p)
    assert r <= D
    return r, D, a + min(D, max(r, b if r <= a else 0))


def punctures(q):
    return [(1, -1, 1, q), (0, 1, 1, q), (1, 0, 1, q)]


def check_examples(p):
    trials = 0
    for q in (2, 3, 4, 5, 7, 8, 9, 17, 25, 31, 53):
        if q % p == 0:
            continue
        for r in range(6):
            for d in range(7):
                pts = [(1, 0), (1, p**r), (1, p**d)]
                if d != r:
                    pts.append((1, p**r + p**d))
                else:
                    pts.append((1, 2 * p**r))
                m = geometry(pts, q, p)[2]
                for h in (0, 1):
                    R = [(x, y, h, q) for x, y in pts]
                    if m + h > 0:
                        assert inventory(R, p, m + h)["invertible"]
                    assert not inventory(R, p, m + h + 1)["invertible"]
                    trials += 1
    return trials


def run():
    for (x, y, _, _), M, e in zip(
        punctures(3), check_punctures(), (1, 1, -1), strict=True
    ):
        assert [[e * M[i][j] - int(i == j) for j in (0, 1)] for i in (0, 1)] == [
            [-2 * x * y, 2 * x * x],
            [-2 * y * y, 2 * x * y],
        ]
    block = punctures(3)
    pairs = []
    for k in range(1, 9):
        pair = [inventory(R, 2, k) for R in combinations(block, 2)]
        # The fourth profile coordinate depends on the chosen transverse vector.
        for key in ("all", "invertible", "minimum"):
            assert len({M[key] for M in pair}) == 1
        t = inventory(block, 2, k)
        assert bool(pair[0]["invertible"]) == (k <= 4)
        assert bool(t["invertible"]) == (k <= 2)
        assert pair[0]["minimum"] == 2 * max(k - 4, 0)
        assert t["minimum"] == 2 * max(k - 2, 0)
        pairs.append({"k": k, "pair": pair[0], "triple": t})
    counts = {p: check_examples(p) for p in (2, 3, 5, 7)}
    examples = []
    for p in (2, 3, 5, 7):
        D = [(1, v, (v * v + v + 1) % 7, (v + 1) * p + 1) for v in range(100)]
        D.extend([(0, 1, 3, p + 1), (2, 1, 4, 2 * p + 1)])
        c = compress(D, p)
        E = [D[i] for i in c]
        pattern = []
        for k in (1, 2, 4, 7, 10, 20):
            j = inventory(D, p, k)
            assert j == inventory(E, p, k)
            pattern.append([k, j["profile"], j["minimum"]])
        examples.append(
            {"prime": p, "directions": len(D), "retain": c, "values": pattern}
        )
    return {"work65": pairs, "cluster_tests": counts, "reductions": examples}
