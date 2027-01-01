"""One leaf pays once. Physical Walsh pair identities and Pappus fibres."""

from collections import Counter
from itertools import combinations, product

from ..sixty.observations_design_pappus import LINES, RADII, US, letters
from ..sixtytwo.observations_joint import PRICE, N, half, past, proof
from ._write import emit


def levy():
    p = proof()
    G = p["good"]
    C = p["aligned"]
    _, d, b, *_ = PRICE.values()
    for m, *_, t, L in p["local"]:
        e = 6 * (m - 6) + 2 * (t - 2 * (m - 6))
        assert (L * G ** (m - 7)) ** 3 * 50**e > C ** (3 * (m - 6)) * 81**e
    floor = (b * d) ** 9
    assert floor * G**2 * 50**24 > C**3 * 81**24 and G * 50**8 > C * 81**8
    assert 9 ** (18 * 1725) * G ** (1725 - 6 * 7) * (81 * C) ** (6 * 7) > N ** (
        18 * 1725
    ) * 50 ** (6 * 7)
    K = []
    for group in RADII:
        if "a" in group:
            continue
        for a, b in combinations(group, 2):
            K.append(
                [
                    tuple(x for x in letters((a, b, c)) if len(x) == 3)
                    for c in US
                    if c not in group
                ]
            )
    profiles = Counter()
    for chart in product(*K):
        counts = Counter(a for v in chart for a in v)
        if len(counts) != 9:
            continue
        heavy = {i for i in LINES if counts[i] > 1}
        sizes = tuple(sorted(counts[v] for v in heavy))
        n = sum(not heavy.isdisjoint(v) for v in chart)
        assert n >= 3 and sum(s - 1 for s in sizes) == 3
        profiles[sizes, n] += 1
    assert min(n for S, n in profiles) == 3
    return {
        "local": len(p["local"]),
        "excess": [7, 1725],
        "profiles": [[*k, v] for k, v in sorted(profiles.items())],
        "planes": half(),
    }


def trace():
    board = past(60, "batchdistance")
    # Actual projective obstruction on the first LX pivot rectangle.
    # Row pair sums and differences, column data encoded as weights.
    from fractions import Fraction as Q

    x = [(0, 1), (2, 6), (7, 14)]
    y = [(0, 8), (2, 6), (11, 12)]
    a = Q(-5)
    b = Q(-1, 2)
    s = (1 - a) / (a + 3)
    v = (1 + b) / (1 + a)
    u = a * v - 1
    w = (s * u - 1) / v

    def pair(x, y):
        return ((x + y) / 2, (x - y) / 2)

    A = [pair(Q(1), (1 - v) / u), pair(Q(1), a), pair(s, w)]
    B = [pair(Q(1), 1 - 2 * (s - 1) / (s - w)), pair(Q(1), (a + 3) / (a - 1)), (u, v)]

    def val(x):
        def power(k):
            j = 0
            while k % 3 == 0:
                j += 1
                k //= 3
            return j

        assert x
        return power(x.numerator) - power(x.denominator)

    out = []
    for (i, j), (k, l) in product(enumerate(x), enumerate(y)):
        S = [
            sum(
                ((-1) ** ((u & v).bit_count() % 2)) * a * b
                for u, a in zip(j, A[i], strict=True)
                for v, b in zip(l, B[k], strict=True)
            )
        ]
        assert S == [1]
        r, t = map(val, A[i])
        p, q = map(val, B[k])
        invert = ((j[0] ^ j[1]) & (l[0] ^ l[1])).bit_count() % 2
        if invert and r == t and p == q:
            assert r + p == 0
        out.append([i, k, r, t, p, q, invert])
    return {
        "rows": [[str(x) for x in v] for v in A],
        "cols": [[str(x) for x in v] for v in B],
        "tests": out,
        "baseline": list(board.keys()),
    }


if __name__ == "__main__":
    from ..sixtyone.observations_triangles import replay
    from ..sixtytwo.observations_joint import masks

    emit(
        lambda: {
            "pappus": levy(),
            "walsh": trace(),
            "controls": replay(),
            "retirements": masks(),
        }
    )
