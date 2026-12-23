"""Exact upper envelope partition and fifth-level check at one price."""

from fractions import Fraction as F
from itertools import combinations
from math import lcm

from ..fortythree import insurance as ins

try:
    from gmpy2 import gcd
    from gmpy2 import mpz as Z
except ImportError:
    from math import gcd

    Z = int


def certify(purchase, ratio, checked=None, losses=2):
    # Share only fully verified bank/survivor pairs at the same price.
    if checked is None:
        checked = set()
    H, _, banks = ins.covers()
    V = [ins.direction(F(x), F(y)) for x, y in [(0, 0), (1, 0), (0, 1)]]
    m = lcm(*(x.denominator for w in V for x in w))

    def form(z):
        a, b, c = [Z(int(m * ins.old.f.x.x.dot(z, w))) for w in V]
        return a, b - a, c - a

    added = [tuple(map(form, ins.old.extra([j]))) for j in H]
    sheets = [
        tuple(map(form, ins.old.f.bank() + ins.old.extra(sorted(S)))) for S in banks
    ]
    p, q = Z(ratio.numerator), Z(ratio.denominator)
    square = ((1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1))
    stats = dict(banks=0, cells=0, faces=0)

    def at(f, v):
        return f[0] * v[0] + f[1] * v[1] + f[2] * v[2]

    def half(P, V):
        result = []
        for i, b in enumerate(V):
            a = V[i - 1]
            if a * b < 0:
                u, v = P[i - 1], P[i]
                t = tuple(abs(b) * x + abs(a) * y for x, y in zip(u, v))
                d = gcd(*t)
                result.append(tuple(x // d for x in t))
            if b >= 0:
                result.append(P[i])
        return tuple(result)

    def verify(P, rows, top, need):
        stats["cells"] += 1
        M = [p * at(top, u) for u in P]
        pending = []
        for row in rows:
            vals = [q * at(row, u) for u in P]
            if all(x >= m for x, m in zip(vals, M)) or all(
                -x >= m for x, m in zip(vals, M)
            ):
                need -= 1
                if need == 0:
                    return
            elif any(abs(x) > m for x, m in zip(vals, M)):
                pending.append((row, vals))
        if not pending or len(pending) < need:
            u = tuple(map(sum, zip(*P)))
            scores = sorted(abs(at(r, u)) for r in bank)
            assert scores[-5] * q < scores[-1] * p
            return [list(map(int, u)), str(F(int(scores[-5]), int(scores[-1])))]
        row, vals = pending[0]
        if not any(x > m for x, m in zip(vals, M)):
            vals = [-x for x in vals]
        D = [x - m for x, m in zip(vals, M)]
        assert min(D) < 0 < max(D)
        L = [r for r, z in pending]
        return verify(half(P, D), L, top, need) or verify(
            half(P, [-x for x in D]), L, top, need
        )

    for i, S in enumerate(banks):
        for t in combinations(purchase, len(purchase) - losses):
            if (i, t, ratio) in checked:
                continue
            stats["banks"] += 1
            bank = sheets[i] + sum((added[j] for j in t if H[j] not in S), ())
            # Test only signed forms that attain a maximum on a
            # positive-area piece. Continuity handles all common edges.
            signed = bank + tuple(tuple(-x for x in r) for r in bank)
            for top in sorted(set(signed)):
                P = square
                for other in signed:
                    if other == top:
                        continue
                    f = tuple(x - y for x, y in zip(top, other))
                    D = [at(f, v) for v in P]
                    if max(D) <= 0:
                        P = ()
                        break
                    if min(D) < 0:
                        P = half(P, D)
                if P:
                    stats["faces"] += 1
                    bad = verify(P, bank, top, 5)
                    if bad:
                        return [purchase, i, t, bad, stats]
            checked.add((i, t, ratio))
    return [purchase, i, t, None, stats]
