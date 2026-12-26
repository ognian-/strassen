"""Two-row adverse witnesses and exclusions outside the high-cap slab."""

from itertools import pairwise

from gmpy2 import mpq as Q

from ._clockopt import val
from ._drift import DEN, J, coeff, controls, cuts, jobs

GRID = 10**30


def direct(U, q):
    a, d = q.numerator, q.denominator
    F, G, P = [], [], []
    for i, (x, y, z) in enumerate(U):
        for s in (-1, 1):
            t = s * x * d * DEN
            base = s * y * d * DEN
            center = base + s * z * a * DEN
            cost = a * abs(z)
            F.append((t, center + cost, (i, s)))
            G.append((t, center - cost, (i, s)))
            P.append((t, base, (i, s)))
    return F, G, P


def crossing(f, l, r):
    a, b, c = f
    if not l and (a > 0 or a == 0 and (b > 0 or b == 0 and c >= 0)):
        return Q(0), Q(0)
    if c < 0:
        t = Q(-b, 2 * c)
        if l < t < r:
            r = t
    if val(f, r) < 0:
        return None
    assert val(f, l) < 0 or not l
    m = int(l * GRID)
    n = -int((-r * GRID).__floor__())
    while n - m > 1:
        k = (m + n) // 2
        if a * GRID**2 + k * (b * GRID + c * k) < 0:
            m = k
        else:
            n = k
    return max(l, Q(m, GRID)), min(r, Q(n, GRID))


def first(U, q, end):
    F, G, P = direct(U, q)
    data = [cuts(t, i, end) for t, i in ((F, 5), (G, 1), (P, 5), (P, 1))]
    E = sorted(set.union(*(a for a, r in data)))
    for a, b in pairwise(E):
        t = (a + b) / 2
        rows = [win(t) for e, win in data]
        v = rows[1]
        assert v[0] + a * v[1] > 0 and v[0] + b * v[1] > 0
        f = coeff(*rows)
        z = controls(f, a, b)
        assert a or not z[0]
        if (a and z[0] >= 0) or z[1] >= 0 or z[2] >= 0:
            h = crossing(f, a, b)
            if h is not None:
                return len(E) - 1, (*h, f, tuple(row[2] for row in rows))
    return len(E) - 1, None


def realize(U, q, winner):
    a, b, f, roles = winner
    ((i, s), (j, r), *_rest) = roles
    assert i != j
    drift = {i: s * (1 if U[i][2] > 0 else -1), j: -r * (1 if U[j][2] > 0 else -1)}
    # Turn every other coefficient back to its unperturbed value.
    d = q.denominator * DEN
    M = []
    T = []
    for k, (x, y, z) in enumerate(U):
        for h in (-1, 1):
            M.append(
                (
                    h * x * d,
                    h * (y * d + q.numerator * z * (DEN + drift.get(k, 0))),
                    (k, h),
                )
            )
            T.append((h * x * d, h * y * d, (k, h)))

    def ranks(F, i):
        v = next(f for f in F if f[2] == roles[i])

        def margin(t, g):
            return v[0] - g[0] + t * (v[1] - g[1])

        sides = [(margin(a, g), margin(b, g)) for g in F]
        assert sum(max(p) < 0 for p in sides) == (4 if i % 2 == 0 else 0)
        assert all(min(p) >= 0 or max(p) < 0 for p in sides)
        return v

    rows = [ranks(V, i) for i, V in enumerate((M, M, T, T))]
    assert coeff(*rows) == f and val(f, a) < 0 <= val(f, b)
    return [[i, drift[i]], [j, drift[j]]]


def full(q, hint=None):
    S = jobs()
    h = J
    candidates = []
    count = 0
    front = [13, 1, 123, 0] if hint is None else [hint]
    for j in front + [i for i in range(len(S)) if i not in front]:
        m, r = first(S[j], q, h)
        count += m
        if r:
            h = r[1]
            candidates.append((r[0], j, r))
    a, j, r = min(candidates)
    assert a < h and h - a <= Q(1, GRID)
    assert all(x > h or p[2] == r[2] for x, _j, p in candidates)
    return count, a, h, j, r, realize(S[j], q, r)
