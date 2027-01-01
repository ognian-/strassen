"""Moving quartics, weighted plane slice, and a doubly shifted Jones gate."""

from fractions import Fraction as Q
from functools import cache
from itertools import combinations, combinations_with_replacement
from math import comb, prod

from ..fiftynine.middle import diagrams
from ._write import emit


def roots(R):
    S = sum(R)
    w = [r * (r - S) for r in R]
    g = [prod(r - v for v in R if v != r) for r in R]
    T = [sum(Q(u * r**j, d) for r, u, d in zip(R, w, g, strict=True)) for j in range(3)]
    assert T == [0, 1, 0]
    # Polynomial reduction by one divergence on the seven sextic monomials.
    P = [1]
    for r in R:
        P = [x - r * y for x, y in zip([0, *P], [*P, 0], strict=True)]
    D = []
    for j in range(7):
        k = 0
        # coefficient x^-1 at infinity of (x^2-Sx)*x^j/P^2
        if j == 5:
            k = 1
        if j == 6:
            k = S
        D.append(
            k - sum(Q((2 * r - S) * r**j, d * d) for r, d in zip(R, g, strict=True))
        )
    for l in range(4):
        assert sum(j * v * D[j + l - 1] for j, v in enumerate(P)) == 2 * (l == 2)
        assert sum((4 - j) * P[j] * D[j + l] for j in range(4)) == 2 * (l == 1)
    x, y, z, t = D[::2]
    res = (x * t - y * z) ** 2 - 4 * (x * z - y * y) * (y * t - z * z)
    H = [r for r in R if r > 0 and -r in R]
    for r in H:
        assert all(D[i + 4] - 2 * r * r * D[i + 2] + r**4 * D[i] == 0 for i in (0, 2))
    if res:
        assert not H
    return [R, w, list(map(str, D)), str(res), len(H)]


def families():
    X = [roots(R) for R in combinations(range(-5, 6), 4)]
    return {
        "sample": [roots(R) for R in [(-2, -1, 1, 2), (-1, 0, 1, 2), (0, 1, 2, 3)]],
        "counts": [
            [k, sum(v[-1] == k for v in X), sum(v[-1] == k and v[-2] == "0" for v in X)]
            for k in range(3)
        ],
        "exceptions": [r for r in X if not r[-1] and r[-2] == "0"][:5],
    }


def sites(a, b):
    T = list(combinations(range(6), 3))
    L = list(combinations(range(4), 2))
    U = [(a - 1, 1 - b), (-1, 1 - b), ((2 * a - 1) * (2 - b), 2 * (a - 1) * (b - 1))]
    for D in diagrams(3):

        def read(t, D=D):
            return (
                (-1) ** sum(j in t for i, j in D)
                if all((i in t) != (j in t) for i, j in D)
                else 0
            )

        for s in L:
            A = B = C = Z = 0
            for t in T:
                f = int(4 in t)
                c, d = (int(i in t) for i in s)
                y = a**f * b ** int(5 in t) * read(t)
                m = 1 + f + c + d
                A += c * d * y
                B += int(f + c * d > 0) * y
                C += (1 + comb(m, 2) + int(m == 4)) * y
                Z += f * y
            x = read((*s, 4))
            r = -read((*s, 5))
            assert [A, B, C] == [h * x + k * r for h, k in U] and Z == 0, (
                a,
                b,
                A,
                B,
                C,
                U,
                x,
                r,
            )
    return U


def panels(rows):
    # Three complementary pairs of anchors. Select six possible scalar measurements per pair.
    def key(W):
        M = [v for u in W for v in (u, u[::-1])]
        diffs = [x - y for x, y in M]
        det = [x * v - y * u for (x, y), (u, v) in combinations(M, 2)]
        return diffs, det

    def relevant(n):
        return n > 1 and all(n % d for d in range(2, n))

    bound = max(abs(z) for A in rows for V in key(A) for z in V)
    F = [0] + [p for p in range(2, bound + 1) if relevant(p)]

    def marks(P):
        bad = deficient = 0
        for j, W in enumerate(rows):
            M = [v for u in W for v in (u, u[::-1])]
            V = [w for i, w in enumerate(M) if P >> i & 1]
            for k, p in enumerate(F):
                z = 1 << (j * len(F) + k)
                if not any((x - y) % (p or bound + 1) for x, y in V):
                    bad |= z
                if not any(
                    (x * v - y * u) % (p or bound + 1)
                    for (x, y), (u, v) in combinations(V, 2)
                ):
                    deficient |= z
        return bad, deficient

    table = [marks(i) for i in range(64)]

    @cache
    def rules(P):
        bad, d = table[P]
        after = d
        for j in range(6):
            if P >> j & 1:
                b, z = table[P ^ (1 << j)]
                bad |= b
                after |= z
        return bad, d, after

    def price(mask):
        allowed = [i for i in range(64) if not i & ~mask and not rules(i)[0]]
        hits = []
        for x, y, z in combinations_with_replacement(allowed, 3):
            if all(
                not rules(r)[1] & rules(s)[2]
                for r, s in ((x, y), (y, x), (x, z), (z, x), (z, y), (y, z))
            ):
                hits.append([x.bit_count() + y.bit_count() + z.bit_count(), x, y, z])
        return min(hits) if hits else None

    return [price(t) for t in [15, 63]]


def run():
    U = [sites(a, b) for a, b in [(2, 1), (1, 2), (2, 2), (3, 2), (2, 3)]]
    return {
        "quartic": families(),
        "rows": U,
        "orientations": [panels(U[3:]), panels(U[3:4]), panels(U[4:])],
        "planes": [
            [j, [i for i in range(3) if j + i <= 5 and 7 - j - i <= 5]]
            for j in range(6)
        ],
    }


if __name__ == "__main__":
    emit(run)
