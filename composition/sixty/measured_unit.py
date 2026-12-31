"""LX. Unit-radius logs at all four marked visits and Niven controls."""

from itertools import combinations, pairwise

import sympy as sy
from mpmath import iv

from .measured import SPLIT, save
from .measured_angles import power


def expand(d):
    # C(k)=sum_h h*a[h] * indicator(h divides k).
    S = {1: 1}
    for p, n in zip((2, 3, 5, 7, 11), d, strict=True):
        if n == 1:
            S = {**{h: -a for h, a in S.items()}, **{p * h: a for h, a in S.items()}}
        if n == 2:
            S.update({p * h: a * (p - 2) for h, a in S.items() if p > 2})
    return S


def clients():
    marks = (2, 3, 5, 7, 11)
    labels = list(combinations(marks, 2))
    seq = {}
    for A, B in combinations(labels, 2):
        d = tuple((A + B).count(p) for p in marks)
        seq[d] = [A[0] * A[1], B[0] * B[1]]
    assert len(seq) == 35
    result = []
    poly = {}
    for d, tag in seq.items():
        C = expand(d)
        n = sum(h * a for h, a in C.items())
        assert n == sy.totient(tag[0]) * sy.totient(tag[1])
        K = [sum(h * a for h, a in C.items() if k % h == 0) for k in range(1, 12)]
        result.append((C, tag))
        poly[d] = [n, K]
    diff = []
    for (m, K), (n, L) in combinations(poly.values(), 2):
        if m == n:
            t = next(i for i in range(11) if K[i] != L[i])
            assert (K[t] - L[t]) % (t + 1) == 0
            diff.append(abs((K[t] - L[t]) // (t + 1)))
    assert max(diff) <= 10
    return result, {"equal_degree_pairs": len(diff), "largest": max(diff)}


def records(offset):
    boards, summary = clients()
    all_h = sorted(set().union(*(set(C) for C, _ in boards)))
    saved = iv.dps
    try:
        iv.dps = 55
        logs = []
        mark = sum(2 * iv.atan2(v, u) for u, v in SPLIT.values()) if offset else 0
        if offset == 29:
            mark = 2 * iv.atan2(2, 5)
        minimum = 10.0
        degrees = sorted({sum(k * a for k, a in C.items()) for C, tag in boards})
        for p in set(SPLIT) - {29}:
            assert all(2 * power(21, 20, n)[1] % p**4 for n in degrees)
        for p, (u, v) in SPLIT.items():
            for j in range(1, 5):
                for sign in [1, -1] if offset else [1]:
                    x = mark + sign * j * 8 * iv.atan2(v, u)
                    values = {h: iv.log(abs(2 * iv.sin(h * x / 2))) for h in all_h}
                    minimum = min(
                        minimum, *[float(iv.exp(t).a) for t in values.values()]
                    )
                    for C, tag in boards:
                        L = sum(a * values[h] for h, a in C.items())
                        logs.append((L, [p, j, sign, *tag]))
        logs.sort(key=lambda t: float(t[0].mid))
        gaps = [(b - a, x, y) for (a, x), (b, y) in pairwise(logs)]
        assert all(g > 0 for g, x, y in gaps)
        r, k, l = min(gaps, key=lambda z: float(z[0].mid))
        bits = next(
            b for b in range(1, 100) if all(g > 2 ** (1 - b) for g, x, y in gaps)
        )
        assert r < 2 ** (2 - bits)
        return {
            "chord": minimum,
            "classes": len(logs),
            "gap": float(r.mid),
            "bits": bits,
            "near": [k, l],
            "checks": summary,
        }
    finally:
        iv.dps = saved


def niven():
    x = sy.Symbol("x")

    def unit(n):
        X = sy.Poly(sy.cyclotomic_poly(n, x), x)
        return X.as_expr() ** 2 / x ** X.degree()

    out = {}
    for n in (4, 6, 24, 30):
        M = sy.Poly(sy.cyclotomic_poly(n, x), x)

        def norm(t, M=M):
            return sy.Poly(sy.expand(unit(t) * x**60), x).rem(M).as_expr()

        classes = {}
        for d in (6, 10, 14, 22, 15, 21, 33, 35, 55, 77):
            classes.setdefault(norm(d), []).append(d)
        out[n] = [c for c in classes.values() if len(c) > 1]
    return out


if __name__ == "__main__":
    save(
        {
            "common": records(True),
            "unmarked": records(False),
            "reused": records(29),
            "niven": niven(),
        }
    )
