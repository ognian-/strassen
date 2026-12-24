"""A common supporting inequality for four spokes and renewed triangle certificates."""

from collections import Counter
from fractions import Fraction as F
from itertools import product
from math import isqrt

from ..fifty.geometry import boundary, box, square
from ..fiftyone.metric import D, certificate, pair
from ..fortyfive.pilots.verify import corners, cross
from .common import old


def wheel():
    def upper(A):
        lo = [0] * 4
        hi = [0] * 4
        rim = 0
        for i in range(4):
            j = (i + 1) % 4
            x, y, r = pair(*A[i], *A[j])
            lo[i] += x[0]
            lo[j] += y[0]
            hi[i] += x[1]
            hi[j] += y[1]
            if i >= 2:
                a, c = A[i][0], A[j][0]
                h = isqrt(D**2 * (D - a) * (D - c) // (4 * (D**2 - a * c))) + 1
                rim += min(r[1], h)
        z, w = hi[1], hi[3]
        q = hi if w >= z else lo
        x = q[0] + q[2]
        return rim + w * (x + 2 * z) // max(1, x + z + w) + 1

    stack = [([(0, D)] * 4, 0)]
    hist = Counter()
    peak = 0
    while stack:
        A, k = stack.pop()
        v = upper(A)
        if 5 * v <= 7 * D:
            peak = max(v, peak)
            hist[k] += 1
            continue
        i = k % 4
        a, b = A[i]
        m = (a + b) // 2
        assert m > a
        stack.extend((A[:i] + [q] + A[i + 1 :], k + 1) for q in [(a, m), (m, b)])
    y = []
    for j in range(50950, 51050, 5):
        S = certificate(j, j + 5)
        t = S[2] + 2 * S[4] + S[5]
        a = int(float(t.a) * 100000) - 1
        assert 100000 * t > a > 140000
        y.append([j, a])
    return {"bound": peak, "scale": D, "hist": sorted(hist.items()), "target": y}


def optimize(A, n, w):
    import numpy as np
    from scipy.optimize import differential_evolution

    P = [
        p
        for j, k in product(range(9), repeat=2)
        for p in square(A + F(w * j, 8), n + F(w * k, 8))
    ]
    T = np.array([[(l + h) / 2 for l, h in box(p)] for p in P], float)

    def score(t):
        v = np.array([boundary(x) for x in sorted(t)])
        x, y = v.T
        return -np.min(
            np.diff(x, append=x[0]) * (T[:, 1, None] - y)
            - np.diff(y, append=y[0]) * (T[:, 0, None] - x)
        )

    opt = differential_evolution(
        score, [(0, 0.08), (0.20, 0.41), (0.42, 0.64)], seed=52, tol=1e-7
    )
    return sorted(round(x * 10**8) for x in opt.x)


def ellipse(m, n, w, U):
    # Every square corner depends on (p,t) in [m,m+w] x [n,n+w].
    # An extremum in the two-dimensional image is attained on its boundary.
    T = [boundary(F(x, 10**8)) for x in U]
    points = []
    for a0, b in product([m, m + w], [n, n + w]):
        points += square(a0, b)
    # lambda*x^2 + mu*y^2 = 1, plus the endpoint range of x^2.
    arcs = []

    def arc(a, b, z, r, l, h):
        u, v = sorted([F(2 * a + 1, 2 * (2 + a + b)), F(2 * z + 1, 2 * (2 + z + r))])
        arcs.append((l, h, u, v))

    for delta in [0, 1]:
        low = m + delta * n
        arc(low, 0, low + (1 + delta) * w, 0, F(1), F(3))
        for t in (n, n + w):
            a = m + delta * t
            arc(a, t, a + w, t, F(1), F(2 * t + 3, 2 * t + 1))
        for p in (m, m + w):
            c = F(2 * p + 1 - delta, 2)
            arc(p + delta * n, n, p + delta * (n + w), n + w, 1 + 1 / c, 1 - delta / c)
    tangents = []
    for i, (a, b) in enumerate(zip(T, T[1:] + T[:1])):
        for z in points:
            if min(cross(a, b, p) for p in corners(box(z))) <= 0:
                return None
        x, y = b[1] - a[1], a[0] - b[0]
        if x < 0 and y < 0:
            continue
        assert x > 0 and y > 0
        h = x * a[0] + y * a[1]
        assert h > 0
        for j, (u, v, L, R) in enumerate(arcs):
            W = x * x / u + y * y / v
            if L <= (x / u) ** 2 / W <= R:
                if h * h <= W:
                    return None
                tangents.append([i, j, str(h * h - W)])
    return tangents


def triangles():
    log = []
    for a, n, _, history, _ in old("geometry"):
        m = a[0]
        w = len(history) + 1
        tested = []
        from ..fortysix.geometry import exclude

        for d in range(w, w + 11):
            U = optimize(m, n, d)
            z = ellipse(m, n, d, U)
            tested.append([d, U, z])
            if z is None:
                P = [
                    p
                    for a0, b in product([m, m + d], [n, n + d])
                    for p in square(a0, b)
                ]
                hist = exclude(P, limit=16384)
                tested[-1].append(hist)
                if hist[-1][1] < 0:
                    break
        log.append([m, n, tested])
        assert tested[-1][2] is None and tested[-1][3][-1][1] < 0
        assert all(q[2] is not None for q in tested[:-1])
    return log


def run(times, inputs):
    return {"wheel": wheel(), "triangles": triangles()}
