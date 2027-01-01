"""Read-only LXI steering checks. Run at repository root with PYTHONPATH=$PWD."""

from collections import Counter
from fractions import Fraction as Q
from itertools import combinations, permutations
from math import comb, prod

import sympy as sp
from sympy.matrices.normalforms import smith_normal_form

from composition.sixty.lieproducts import OMEGA, P, edges
from composition.sixty.periods import EDGES, signals


def signs(sequence):
    return (-1) ** sum(x > y for x, y in combinations(sequence, 2))


def faces(n):
    V = tuple(range(n))
    subsets = [s for k in range(2, n + 1) for s in combinations(V, k)]
    basis = [(s, h) for s in subsets for h in s[1:]]
    d = len(basis)
    assert d == 2 ** (n - 1) * (n - 2) + 1
    E = [(x, x | (1 << i)) for x in range(2**n) for i in V if not (x >> i) & 1]
    # Signed sums of oriented squares, using just the two named axes.
    C = sp.zeros(len(E), d)
    for col, (s, h) in enumerate(basis):
        i = s[0]
        other = [j for j in s if j != h and j != i]
        for m in range(len(other) + 1):
            for t in combinations(other, m):
                x = sum(1 << j for j in t)
                a, b = x + (1 << i), x + (1 << h)
                y = b + (1 << i)
                for edge, sgn in [((x, a), 1), ((a, y), 1), ((b, y), -1), ((x, b), -1)]:
                    C[E.index(edge), col] += (-1) ** (len(other) - m) * sgn
    B = sp.zeros(2**n, len(E))
    for j, (x, y) in enumerate(E):
        B[x, j], B[y, j] = -1, 1
    assert (B * C).is_zero_matrix

    def family(neg, pos):
        def row(s, h):
            return [
                (pos[h] - neg[h])
                * prod((pos[j] if x & (1 << j) else neg[j]) for j in s if j != h)
                if y - x == 1 << h
                else 0
                for x, y in E
            ]

        R = sp.Matrix([row(s, h) for s, h in basis])
        # Include the omitted disk class, checking its signed relation on cycles.
        for s in subsets:
            assert (
                sp.ones(1, len(s)) * sp.Matrix([row(s, h) for h in s]) * C
            ).is_zero_matrix
        return R

    W = family([0] * n, [1] * n)
    assert W * C == sp.eye(d)
    if n == 4:
        assert W[:, [E.index(tuple(x)) for x in EDGES]] == sp.Matrix(
            signals()[0].tolist()
        )
    rot = family([1] * n, [1] * n) * C
    assert rot.is_zero_matrix
    refl = family([-1] * n, [1] * n) * C
    vals = Counter(
        abs(int(v)) for v in smith_normal_form(refl, domain=sp.ZZ).diagonal()
    )
    assert vals == {2**s: comb(n, s) * (s - 1) for s in range(2, n + 1)}
    assert all(v % 4 == 0 for v in refl)
    R = family([i % 3 - 1 for i in V], [i + 1 for i in V]) * C
    assert R.is_lower
    for j, (s, h) in enumerate(basis):
        assert R[j, j] == prod(i + 2 - i % 3 for i in s)
    for a in V:
        F = []
        for x, y in E:
            l, r = x ^ (1 << a), y ^ (1 << a)
            F.append((E.index((min(l, r), max(l, r))), 1 if r > l else -1))
        M = W[:, [x for x, v in F]] * sp.diag(*[v for x, v in F]) * C
        assert M != sp.eye(d) and any(x % 2 for x in M - sp.eye(d))
        D = sp.diag(*[(-1) ** (a in s) for s, h in basis])
        assert refl * M == D * refl
    for p in permutations(V):
        for s in subsets:
            ps = [p[i] for i in s]
            t = sorted(ps)
            for i, h in enumerate(s):
                j = t.index(p[h])
                # Koszul sign on a disk with the other factors odd.
                sign = signs(ps[:i] + ps[i + 1 :])
                assert (-1) ** (i + j) * sign == signs(ps)
    print(
        n,
        "axes, rank",
        d,
        "centred Smith",
        dict(vals),
        "index",
        2 ** (n * (n - 1) * 2 ** (n - 2)),
    )


def links():
    J = P[4, 5]
    H = J @ OMEGA
    assert (H == -P[6, 7]).all()
    for X in (J + H, J - H, J):
        assert (X == -X.T).all()
        pairs = edges(X)
        assert len(set(sum(pairs, ()))) == 2 * len(pairs)
        print("dyads modulo diagonals", pairs)
    assert (len(edges(J + H)), len(edges(J - H)), len(edges(J))) == (2, 2, 4)
    for s, h in ((18, 16), (3780, 1120)):
        print("square weight", Q(s, s + h), Q(8 * s, 8 * s + 12 * h))
    for x, y, d, degree in ((3, 2, 1, 4), (7, 1, 3, 6)):
        a, b = 1, 0
        for _ in range(degree):
            a, b = a * x - b * y * d, b * x + a * y
        print(degree, "moment", Q(a, (x * x + y * y * d) ** (degree // 2)))


if __name__ == "__main__":
    for n in (3, 4, 5):
        faces(n)
    links()
