"""Parity of one Arthur SL2, projective joint tests, and an integral neutral weight price."""

from collections import Counter
from fractions import Fraction
from itertools import product
from math import factorial, prod

from . import descent as d
from .excursion import joint
from .similitudes import AR, on_base


def values(i, j):
    X, Z, Y = d.TAU, d.rho(d.E), d.image(d.ONE, 1, i)
    if j:
        X, Z, Y = map(d.twist, (X, Z, Y))
    B = d.mul(X, d.exp(Y, 2))
    R = d.cnj(Y, Z)
    v = d.tr(B) ** 2
    h = d.tr(d.mul(B, Z)) * d.tr(d.mul(d.mul(B, Z), R)) * d.tr(Z)
    k = joint(Z, R)
    return v, h, k


def odd_price(m, q=17):
    assert m > 0 and m % 2
    h = m // 2
    return prod((q ** (4 * j) - 1) ** 2 for j in range(1, h + 1))


def v2(n):
    return (n & -n).bit_length() - 1


def table(m):
    A = sum(Fraction(17) ** j for j in range(1 - m, m, 2))
    P = m * A**2
    codes = []
    for i, j in product(d.LABELS, (0, 1)):
        v, h, k = values(i, j)
        a = v + h
        if m % 2:
            a += 1000 * (m**4 * k) ** m
        # The coefficient of the polarized measurement is 1000 P.
        codes.append(a * P)
    assert len(set(codes)) == (8 if m % 2 else 4)
    if m % 2:
        assert v2(odd_price(m)) == 12 * (m // 2) + 2 * v2(factorial(m // 2))
    return {
        "m": m,
        "classes": len(set(codes)),
        "trace_factor": str(P),
        "v2_neutral": v2(odd_price(m)) if m % 2 else None,
    }


def quotient():
    """Compute word traces from a finite group keeping the cocycle and two signs."""
    ids = {x: i for i, x in enumerate(AR)}
    trs = {}
    for i, (g, j) in enumerate(AR):
        vals = tuple(d.tr(d.image(g, j, k)) for k in d.LABELS)
        for word_code in range(8):
            # bottom two bits are generator-count parities. Third is cocycle.
            tr = tuple(
                (-1) ** ((word_code >> 2) * (l // 8)) * v
                for l, v in zip(d.LABELS, vals, strict=True)
            )
            trs[8 * i + word_code] = tuple(
                tuple((-1) ** (((word_code & z).bit_count()) % 2) * v for z in range(4))
                for v in tr
            )
    # Right multiplication in the 128-element group; the error is the top bit.
    R = {}
    for g in AR:
        R[g] = [8 * ids[on_base(x, g)] + 4 * (x[1] * g[0][2] % 2) for x in AR]
    return R, trs


def pairs():
    R, T = quotient()
    record = {}
    for j in (0, 1, 2):
        groups = Counter()
        for x, y in product(d.G, repeat=2):
            A = R[x, 0]
            B = R[y, j]
            # Compress the 4 labels x 4 sign choices by partition refinement.
            colors = [0] * 16
            stack = [0]
            seen = {0}
            while stack:
                g = stack.pop()
                hi = g >> 3
                r = g & 7
                for a in (A[hi] ^ (r ^ 1), B[hi] ^ (r ^ 2)):
                    if a not in seen:
                        seen.add(a)
                        stack.append(a)
                W = T[g]
                if not any(w[0] for w in W):
                    continue
                new = {}
                for i in range(16):
                    key = (colors[i], W[i // 4][i % 4])
                    colors[i] = new.setdefault(key, len(new))
            groups[len({min(colors[i : i + 4]) for i in range(0, 16, 4)})] += 1
        assert max(groups) <= 3
        record[j] = dict(sorted(groups.items()))
    return record


def run():
    scores = [values(i, j) for i, j in product(d.LABELS, range(2))]
    assert [v + h for v, h, k in scores[::2]] == [64, 0, -16, 16]
    return {
        "small_traces": scores,
        "weights": [table(j) for j in range(1, 16)],
        "projective_pairs": pairs(),
    }
