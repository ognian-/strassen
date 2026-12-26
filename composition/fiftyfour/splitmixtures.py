"""A common weighting certificate against every intact move in a free split."""

from collections import Counter
from fractions import Fraction as F

from ._writecost import costs, junction, placement, terminal

CASES = ("00", "01", "02", "03", "000", "001", "002", "003", "012")


def hull(A):
    V = []
    for a, b in sorted(A):
        if V and a <= V[-1][1]:
            V[-1][1] = max(V[-1][1], b)
        else:
            V.append([a, b])
    return V


def cap(R, P):
    return hull(
        [max(a, c), min(b, d)] for a, b in R for c, d in P if max(a, c) <= min(b, d)
    )


def interval(A, B):
    """Solve sum_s max_p (A_sp + t B_sp) <= 0 by integer separating rows."""
    lo, hi = F(0), F(1)
    for left in (True, False):
        while lo <= hi:
            t = lo if left else hi
            x = y = 0
            for M, N in zip(A, B, strict=True):
                i = (t.denominator * M + t.numerator * N).argmax()
                x += int(M[i])
                y += int(N[i])
            if t.denominator * x + t.numerator * y <= 0:
                break
            if left and y < 0:
                lo = F(-x, y)
            elif not left and y > 0:
                hi = F(-x, y)
            else:
                return None
    return (lo, hi) if lo <= hi else None


def encode(R):
    return [[str(a), str(b)] for a, b in R]


def compare(c):
    data = costs(c)
    Z = placement(c)
    T = [terminal(data, Z, x) for x in range(len(junction(len(c))[1]))]
    range_all = [(F(0), F(1))]
    total = Counter()
    classes = Counter()
    harder = []
    for x, L in enumerate(junction(len(c))[1]):
        for a, y in enumerate(L):
            P = [f[x, a] for d, f in data.values()]
            for z in range(len(Z)):
                A = [
                    v[:, z] - w[:, z] - t for v, w, t in zip(T[x], T[y], P, strict=True)
                ]
                r = sum(int(M.max()) for M in A)
                total[r] += 1
                if r <= 0:
                    continue
                W = []
                for b in range(len(Z)):
                    if b == z:
                        continue
                    B = [v[:, b] - v[:, z] for v in T[x]]
                    I = interval(A, B)
                    if I is not None:
                        W.append((b, *I))
                assert W
                R = hull([(u, v) for b, u, v in W])
                classes[tuple(map(tuple, R))] += 1
                range_all = cap(range_all, R)
                harder.append((x, a, z, W))
    assert range_all
    t = next(
        F(i, j)
        for j in range(1, 1000)
        for i in range(j + 1)
        if any(u <= F(i, j) <= v for u, v in range_all)
    )
    rows = []
    for x, a, z, W in harder:
        b, u, v = next(row for row in W if row[1] <= t <= row[2])
        rows.append([x, a, z, b, str(u), str(v)])
    return {
        "corners": "".join(map(str, c)),
        "one_target": sorted(total.items()),
        "all": encode(range_all),
        "classes": [[encode(r), n] for r, n in sorted(classes.items())],
        "common": str(t),
        "changes": rows,
    }


def run(times, inputs):
    return {"cases": [compare(tuple(map(int, C))) for C in CASES]}
