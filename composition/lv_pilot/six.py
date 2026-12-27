"""Triples on a six-point stencil. Evaluate the LIV readings on physical populations."""

import json

import numpy as np
from sympy import sieve

from ..liv_pilot import bridge
from . import interactions as ix
from .waves import BANDS

MASKS = [sum(1 << i for i in t) for t in ix.TRIPLES]
MASS = np.array([i.bit_count() for i in range(64)])
MATCHINGS = []
for tree in bridge.planar.trees(3):
    partner = bridge.planar.matching(bridge.planar.dyck(tree))
    MATCHINGS.append(tuple((i, j) for i, j in enumerate(partner) if i < j))
# LIV's carrier orients an edge from even to odd. As in its tied-prior
# experiment, orient from smaller to larger endpoint here.
SIGNED = [
    [(-1) ** sum(a for a, _ in m) * bridge.cycles.products(m).get(u, 0) for u in MASKS]
    for m in MATCHINGS
]
PAIRS = [[int(set(p) <= set(t)) for t in ix.TRIPLES] for p in ix.PAIRS]


def shift(mask, r=1, sign=1):
    return sum(((mask >> i) & 1) << ((sign * i + r) % 6) for i in range(6))


def transport(v, r, sign=1):
    # Push both a reading and a population by the same permutation.
    return [v[MASKS.index(shift(m, -r * sign, sign))] for m in MASKS]


def offsets():
    actual = bridge.physical(3)
    B = [[actual[shift(m, -r)] for m in MASKS] for r in range(6)]
    assert B == [[ix.offset(t, r) for t in ix.TRIPLES] for r in range(6)]
    return B


def primes(maximum):
    P = np.zeros(maximum + 1, dtype=bool)
    P[np.fromiter(sieve.primerange(2, maximum + 1), dtype=np.int64)] = True
    return P


def counts(bits):
    return np.bincount((1 << np.arange(6)) @ (bits & 1), minlength=64)


def marks(k, c, P):
    h = (k & -k).bit_length() + 1
    a = (6 * k - 1) ** 2 + c
    n = np.arange(a, a + 24 * k).reshape(6, 4 * k)
    q = counts(P[n])
    d = counts(n >> 2)
    for i in range(h):
        n = (n + (n & 1) * (2 * n + 1)) >> 1
        if i == 1:
            t = counts(n)
    split = counts(n)
    assert split[21] + split[42] == 4 * k
    if k % 2:
        assert d[21] == 2 * k + c - 1 and t[21] == d[21] - 1
        assert np.array_equal(t, split)
    else:
        assert d[0] == d[63] == t[0] == t[63] == 2 * k
    if k % 3:
        assert all(q[m] == 0 for m, z in zip(MASKS, ix.Z) if not z)
    return {
        "prime": q,
        "prime_3div" if k % 3 == 0 else "prime_3free": q,
        "digit": d,
        "parity": t,
        "first_split": split,
    }


def fibre(H, B):
    bounds, card = ix.fibre(H)
    (x, X), (y, Y), (z, Z) = bounds
    assert card == sum(
        max(0, min(X, Z - v) - max(x, z - v) + 1) for v in range(y, Y + 1)
    )
    # With one more cubic reading only u=4v, hence u+v=5v, remains.
    lo, hi = max(y, -(-x // 4), -(-z // 5)), min(Y, X // 4, Z // 5)
    assert lo <= 0 <= hi
    C = ix.address_row(list(range(6)))

    def check(u, v):
        K = [h + u * a + v * b for h, a, b in zip(H, ix.A, ix.Z, strict=True)]
        assert min(K) >= 0
        assert all(ix.dot(row, H) == ix.dot(row, K) for row in PAIRS + B)
        assert ix.dot(C, K) - ix.dot(C, H) == 4 * v - u
        assert [
            ix.dot(ix.union_row(t), K) - ix.dot(ix.union_row(t), H) for t in ix.UNIONS
        ] == [u, -v]

    for v in (lo, hi):
        check(4 * v, v)
    for v in {0, max(y, z - X), min(Y, Z - x)}:
        for u in (max(x, z - v), min(X, Z - v)):
            check(u, v)
    return {"bounds": bounds, "count": card, "with_cubic": hi - lo + 1}


def report(q, B):
    H = q[MASKS].tolist()

    def read(rows):
        return [ix.dot(row, H) for row in rows]

    # The cyclic sum of H has only one possible reflection-odd part.
    cyc = [sum(t) for t in zip(*(transport(H, j) for j in range(6)))]
    skew = ix.dot(H, ix.Z)
    assert [a - b for a, b in zip(cyc, transport(cyc, 0, -1))] == [
        skew * z for z in ix.Z
    ]
    for sign in (-1, 1):
        for j in range(6):
            K = transport(H, j, sign)
            assert ix.dot(K, ix.Z) == sign * skew
            assert read(SIGNED) == [
                ix.dot(transport(row, j, sign), K) for row in SIGNED
            ]
    return {
        "weights": [int(q[MASS == i].sum()) for i in range(7)],
        "masks": q.tolist(),
        "support": sum(h > 0 for h in H),
        "triples": H,
        "pairs": read(PAIRS),
        "offsets": read(B),
        "contrasts": read(SIGNED),
        "rotated_marks": [ix.dot(transport(H, 1), row) for row in SIGNED],
        "cyclic_sum_contrasts": [ix.dot(row, cyc) for row in SIGNED],
        "diameter_skew": skew,
        "unions": read([ix.union_row(t) for t in ix.UNIONS]),
        "normalized_cubic": ix.dot(ix.address_row(list(range(6))), H),
        "ambiguity": fibre(H, B),
    }


def panel(a, b, c, P, B):
    data = {}
    for k in range((a + 2) // 3, b // 3 + 1):
        for name, q in marks(k, c, P).items():
            data.setdefault(name, np.zeros(64, dtype=np.int64))[:] += q
    assert np.array_equal(data["prime"], data["prime_3free"] + data["prime_3div"])
    assert data["digit"][21] - data["parity"][21] == sum(
        k % 2 for k in range((a + 2) // 3, b // 3 + 1)
    )
    return {name: report(q, B) for name, q in data.items()}


def run():
    P = primes((2 * BANDS[-1][1] + 1) ** 2 + 1)
    B = offsets()
    return {
        "masks": MASKS,
        "matchings": MATCHINGS,
        "offset_matrix": B,
        "bands": [
            {"radii": [a, b], "centres": {c: panel(a, b, c, P, B) for c in (1, 2)}}
            for a, b in BANDS
        ],
    }


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
