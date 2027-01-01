"""Both directed cells, testing the true dyadic path and the guarded clock."""

from fractions import Fraction as Q
from itertools import pairwise

from ..sixty.observations_radial import past_digits
from ..sixtyone.observations_guard import (
    actual,
    cuts,
    hull,
    intervals,
    lower,
    past,
    probes,
)
from ..sixtyone.observations_sales import ordinary_bound
from ._write import emit


def check(f=12):
    E, d = cuts(f)
    right = sorted(i for i in E if i % 8 == 0 and -d < i * 160 < d)
    left = sorted(i for i in E if i % 8 == 0 and -8 * d < i * 160 < -7 * d)
    k = d.bit_length() + 5
    j = 3**k * d
    n = j.bit_length() + 2 - k
    B = Q(2, 3) ** k
    selected = []
    trials = lost = 0
    by_age = {}
    for i in right:
        for x in range(i * (1 << k) // d + 1, (i + 1) * (1 << k) // d + 1):
            if x % 2 == 0:
                continue
            R = Q(x, 1 << k)
            T = past_digits(k, R, 1)
            trials += 1
            r = R
            for age, v in enumerate(reversed(T), 1):
                r = (r - v) * Q(2, 3)
                if (r + 1) * 16 <= Q(2, 3) ** age:
                    z = Q(1 << (age - 1)) * R - Q(3**age, 2) * r
                    assert (
                        z.denominator == 1
                        and (x - int(z) * (1 << (k + 1 - age))) % 3**age == 0
                    )
                    by_age[age] = by_age.get(age, 0) + 1
                    lost += 1
                    break
            else:
                if not selected or selected[-1][0] != i:
                    selected.append((i, R, T))
                continue
    assert len(selected) >= 2 and len(left) >= 2
    rows = []
    for i, R, T in (selected[0], selected[-1]):
        t = None
        for z in left:
            a = (R - Q(z, d)) * B * (1 << n)
            for x in range(int(a) + 1, int(a + B * (1 << n) / d) + 1):
                if x % 2 == 0:
                    continue
                l = 1 - Q(x, 1 << n)
                L = R - (1 - l) / B
                P = past_digits(n, l, -1) + T
                h = lower(P)
                if intervals(h) != ((L, R),):
                    continue
                u, v = (list(E[j]) + [s] for j, s in [(z, 1), (i, -1)])
                answers = []
                for A in [u, v]:
                    m = lower(A)
                    assert m[0] == h[-1] == 0 and all(
                        not (a & b & 1) for a, b in pairwise(m)
                    )
                    D = P + A
                    lo, hi = hull(D)
                    integer = actual(h + m[1:], D, (lo + hi) / 2)
                    answers.append([m, integer])
                assert Q(z - 1, d) < L < Q(z, d) < Q(i, d) < R < Q(i + 1, d)
                t = [i, z, h, str(L), str(R), answers]
                continue
            if t:
                break
        assert t
        rows.append(t)
    assert not intervals(rows[0][2] + rows[1][5][1][0][1:])
    return {
        "right": right,
        "left": left,
        "k": k,
        "j": n,
        "trials": trials,
        "lost": lost,
        "byage": sorted(by_age.items()),
        "rows": rows,
    }


def rescue():
    from collections import Counter
    from itertools import product

    rows = []
    for f in range(1, 6):
        types = Counter()
        for e in (-1, 1):
            level = [(Q(e), ())]
            for _ in range(f):
                level = [
                    (t, (d, *S))
                    for x, S in level
                    for d in range(-2, 3)
                    if not (S and d & S[0] & 1) and abs(t := (x - d) * Q(2, 3)) < 1
                ]
            for start, S in level:
                d = S[-1]
                for end in (-1, 1):
                    if d & 1:
                        D = (*S[:-1], end)
                        mode = 0
                    elif len(S) == 1 or not S[-2] & 1:
                        D = (*S[:-1], d - e, 0, end)
                        mode = 1
                    else:
                        D = (*S[:-1], d - e + end)
                        mode = 2
                    assert hull(D)[int(end == 1)] == start
                    assert all(not (a & b & 1) for a, b in pairwise(D))
                    branches = 0
                    for W in product(*[[-2, 2] if abs(q) == 2 else [q] for q in D]):
                        try:
                            lo, hi = hull(W)
                        except AssertionError:
                            continue
                        assert W == D and lo < hi
                        branches += 1
                    assert branches == 1
                    types[mode] += 1
        rows.append([f, sorted(types.items())])
    return rows


def run():
    old = past(61, "observations_guard")
    assert old["parity"] == [14, 13, 21]
    for q, w, H, _, checks in past(62, "observations_joint")["finite"]:
        for n, j, _, _, v, c in checks:
            assert (
                ordinary_bound(n, j, 36, H)[0] == v
                and c == n // 2 * (q + w) + q
                and (v < c) == (q == 24)
            )
    F, T = old["first"]
    A, D = cuts(F)
    assert probes(past(60, "observations_radial")["positions"], A, D) == T
    sizes = []
    for f in range(7, 14):
        W, d = cuts(f)
        G = sorted(i for i in W if i % 8 == 0)
        m = 0
        y = -3 * d
        for i in G:
            if (i - y) * len(G) >= 2 * d:
                m += 1
                y = i
        sizes.append([f, d, len(G), m])
    return {
        "packing": sizes,
        "separation": check(),
        "controls": old["parity"],
        "rescue": rescue(),
    }


if __name__ == "__main__":
    emit(run)
