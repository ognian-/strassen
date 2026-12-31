"""Integral and derived Clifford observers on the original octonionic table."""

import argparse
import json
from itertools import combinations, product
from math import comb
from pathlib import Path

import numpy as np

from ..lvi_pilot.transport import E, mul


def table():
    return np.array([[mul(x, y) for y in E] for x in E], dtype=np.int64).transpose(
        0, 2, 1
    )


def modrank(mat, p):
    A = mat.copy() % p
    i = 0
    for j in range(A.shape[1]):
        z = np.flatnonzero(A[i:, j])
        if len(z):
            k = i + z[0]
            A[[i, k]] = A[[k, i]]
            lead = pow(int(A[i, j]), -1, p)
            A[i + 1 :] = (A[i + 1 :] - lead * A[i + 1 :, j : j + 1] * A[i]) % p
            i += 1
    return i


def operators():
    U = table()
    I = U[0]
    assert np.array_equal(I, np.eye(8))
    for k, j in product(range(8), repeat=2):
        assert np.array_equal(U[k].T @ U[j] + U[j].T @ U[k], 2 * (k == j) * I)
    # Stack the actual equations on all elementary matrices.
    matrix_units = np.eye(64, dtype=np.int64).reshape((64, 8, 8))
    rows = [(A @ matrix_units - matrix_units @ A).reshape((64, 64)).T for A in U]
    frame = []
    for d in [0, 2, 4, 6]:
        for S in combinations(range(1, 8), d):
            v = I
            for j in S:
                v = v @ U[j]
            for j in range(1, 8):
                assert np.array_equal(U[j] @ v @ U[j].T, (-1) ** (j in S) * v)
            frame.append(v.ravel())
    F = np.array(frame)
    assert np.array_equal(F @ F.T, 8 * np.eye(64))
    assert modrank(F, 2) == 8
    return U, rows


def classes(U):
    z = {(j, k): int(U[j, k ^ j, k]) for j, k in product(range(8), repeat=2)}
    out = []
    for d in range(8):

        def step(i, j, d=d):
            return z[j, i] * z[j, i ^ d]

        # Contract two stars with centres 0 and 4.
        s = [step(r & 4, r % 4) for r in range(8)]
        permanent = {s[r] * s[r ^ j] * step(r, j) for r in range(8) for j in (1, 2, 3)}
        extra = [{s[r] * s[r ^ j] * step(r, j) for r in range(8)} for j in range(4, 8)]
        if d >= 4:
            assert permanent == {-1, 1}
            out.append("torsion")
        else:
            assert permanent == {1} and all(len(e) == 1 for e in extra)
            plus = [j for j in range(4) if 1 in extra[j]]
            assert len(plus) == (4 if d == 0 else 2)
            if d:
                assert (plus[0] ^ plus[1]) == d
            out.append(plus)
    return out


def masks(U, rows):
    data = []
    for a in range(16):
        active = [1, 2, 3] + [4 + j for j in range(4) if a >> j & 1]
        z = 7 - len(active)
        system = np.vstack([rows[k] for k in active])
        dimensions = [64 - modrank(system, p) for p in (2, 3, 5, 7, 11)]
        assert dimensions == [8 + 8 * (z == 4)] + [1 + comb(z, 2) + int(z == 4)] * 4
        # Idempotents in the actual irreducible model at odd residue characteristics.
        lost = sorted(set(range(1, 8)) - set(active))
        ids = []
        for p in [3, 5, 7, 11]:
            if z >= 2:
                B = U[lost[0]] @ U[lost[1]]
                D = U[lost[0]] @ U[lost[2]] if z >= 3 else np.zeros_like(B)
                pairs = [
                    (i, j)
                    for i in range(p)
                    for j in range(p if z >= 3 else 1)
                    if (1 + i * i + j * j) % p == 0
                ]
                assert bool(pairs) == (z >= 3 or p % 4 == 1)
                if pairs:
                    i, j = pairs[0]
                    M = (U[0] + i * B + j * D) * pow(2, -1, p) % p
                    assert np.all((M @ M - M) % p == 0)
                    assert np.all(system @ M.ravel() % p == 0)
                    assert modrank(M, p) == 4
                    ids.append([p, i, j])
        data.append([a, dimensions, ids])
    return data


def koszul_supports(n):
    from itertools import chain

    return tuple(chain.from_iterable(combinations(range(n), r) for r in range(n + 1)))


def descent(a, b, c):
    """X,Y are private groups. Z is the common part."""
    x, y, z = [set(range(a)), set(range(a, a + b)), set(range(a + b, a + b + c))]
    n = a + b + c
    mixed = []
    V = koszul_supports(n)
    for S in V:
        if not (x.intersection(S) and y.intersection(S)):
            continue
        # The tensor-resolution generator is the two nonempty private wedges
        # with all common axes attached. Compare the actual mixed boundary.
        L = tuple(sorted(x.intersection(S)))
        R = tuple(sorted(y.intersection(S)))
        D = tuple(sorted(z.intersection(S)))
        assert L + R + D == S
        mixed.append(len(S))
    actual = [comb(a + c, j) + comb(b + c, j) for j in range(n + 1)]
    formal = [comb(n, j) + comb(c, j) + mixed.count(j + 1) for j in range(n + 1)]
    assert all(
        f - r == mixed.count(j) + mixed.count(j + 1)
        for j, (f, r) in enumerate(zip(formal, actual, strict=True))
    )
    assert bool(mixed) == bool(a * b)
    return [a, b, c, actual, formal, [mixed.count(j) for j in range(n + 1)]]


def arrangements():
    from itertools import product

    ans = {}
    for n in range(1, 10):
        for k in range(n + 1):
            # Sign labels from conjugation by every square-minus-one generator.
            s = []
            for w in range(1 << n):
                if n % 2 and w.bit_count() % 2:
                    continue
                s.append(w if w.bit_count() % 2 == 0 else ((1 << n) - 1) ^ w)
            assert len(set(s)) == 1 << (2 * (n // 2))
            t = [i for i in s if i < (1 << k)]
            assert set(t) == {
                w for w in range(1 << k) if n % 2 == 0 or w.bit_count() % 2 == 0
            }
            if n == k:
                ans[n] = [sum(w.bit_count() == r for w in t) for r in range(k + 1)]
    tests = []
    for a, b, c in product(range(5), repeat=3):
        if a + b + c <= 8:
            tests.append(descent(a, b, c))
    return ans, tests


def lift():
    """Comparison from the 4-variable Koszul to the two-term complex, mod two."""
    subs = koszul_supports(4)
    left = {0, 1}

    def edge(S, i):
        return tuple(v for v in S if v != i)

    # D2 sends the four mixed wedges to the four minimal generators of IJ.
    # Check higher comparison maps over F2[t] before setting t to zero.
    mixed = {s for s in subs if left.intersection(s) and set(s) - left}
    ranks = []
    for d in (2, 3, 4):
        basis = [s for s in mixed if len(s) == d]
        ranks.append(len(basis))
        for s in basis:
            if d == 2:
                # The two lifted terms cancel in R. Each survives in one summand.
                assert len(left.intersection(s)) == 1
                continue
            terms = [(i, edge(s, i)) for i in s if edge(s, i) in mixed]
            tensor = [
                (i, edge(s, i))
                for i in s
                if sum((k in left) == (i in left) for k in s) > 1
            ]
            assert terms == tensor
    assert ranks == [4, 4, 1]
    return ranks


def linear():
    import sympy as sp

    arms = {
        "independent": sp.eye(4),
        "one": sp.ones(4, 1),
        "pairs": sp.Matrix([[1, 0], [1, 0], [0, 1], [0, 1]]),
        "dependent": sp.Matrix([[1, 0, 0], [0, 1, 0], [0, 0, 1], [1, 1, 1]]),
        "nonprimitive": sp.Matrix([[1, 0], [1, 2], [0, 1], [2, 1]]),
    }
    out = {}
    for name, M in arms.items():
        data = []
        for p in (0, 2, 3, 5, 7, 11):
            v = [0] * 5
            w = []
            for S in koszul_supports(4):
                if len(S) % 2:
                    continue
                N = M[list(S), :]
                r = (
                    N.rank()
                    if not p
                    else modrank(
                        np.array(N.tolist(), dtype=np.int64).reshape(len(S), M.cols), p
                    )
                )
                for j in range(5):
                    v[j] += comb(len(S) - r, j)
                w.append(r)
            data.append([p, v, w])
        out[name] = data
    return out


def weighted(blocks):
    from math import gcd

    # Compare invariant factors on the three pairs, with entry and minor gcds.
    def profile(v):
        record = [min(v)]
        for pair in blocks[1:4]:
            other = sorted(set(range(4)) - set(pair))
            r = min(v[i] for i in pair)
            s = min(v[i] for i in other)
            col = [[2**t, (-1 if i in pair else 1) * 2**t] for i, t in enumerate(v)]
            x = gcd(*(p for z in col for p in z))
            y = gcd(*(a * d - b * c for (a, b), (c, d) in combinations(col, 2)))
            m = min(r, s)
            M = max(r, s) + 1
            assert (x, y) == (2**m, 2 ** (m + M))
            record.append([m, M])
        return record

    cases = set()
    for v in product(range(4), repeat=4):
        t = profile(v)
        cases.add(tuple(b for z in t[1:] for b in z))
        w = list(v)
        w[v.index(max(v))] += 3
        assert t == profile(w)
    return [len(cases), profile([1, 2, 3, 4]), profile([1, 2, 3, 9])]


def run():
    U, rows = operators()
    blocks = classes(U)
    shapes, charts = arrangements()
    true = [
        1 + comb(4, j) + 6 * comb(2, j) + 4 * (comb(1, j) + comb(5, j))
        if j == 0
        else comb(4, j) + 6 * comb(2, j) + 4 * (comb(1, j) + comb(5, j))
        for j in range(6)
    ]
    assert true == [16, 40, 52, 44, 21, 4]
    return {
        "masks": masks(U, rows),
        "blocks": blocks,
        "comparison": lift(),
        "diagonal": weighted(blocks),
        "integral": true,
        "charts": charts,
        "even": shapes,
        "linear": linear(),
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, required=True)
    args = cli.parse_args()
    args.out.write_text(json.dumps(run(), sort_keys=True, indent=2) + "\n")
