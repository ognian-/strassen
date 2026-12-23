"""Restrict a price cell to the edge and split out the replacement allocation."""

from fractions import Fraction as F

from .common import get


def interval(forms, r, t, fee):
    lo, hi = F(0), F(1)

    def intercept(q):
        a, b, c, d, e = q
        return a + d + e * t + fee * max(1, forms[q][-1].bit_count())

    for q in forms:
        a = r[1] - q[1]
        b = intercept(q) - intercept(r)
        if a == 0:
            if b < 0:
                return None
        elif a > 0:
            hi = min(hi, F(b, a))
        else:
            lo = max(lo, F(b, a))
    return [str(lo), str(hi)] if lo <= hi else None


def run(times, inputs):
    z = get("witness")
    out = []
    for i, r, old in z["edges"]:
        forms = {tuple(f): plan for f, plan, *_ in z["panels"][i][-1]}
        rows = [
            [interval(forms, tuple(r), e, k) for e in [0, 1]] for k in (0, 1, 4, 16, 64)
        ]
        assert rows[0] == old
        out.append([i, r, rows])
    return out
