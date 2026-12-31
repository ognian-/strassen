"""Rank-four exterior obstructions checked against exact integral saturation."""

from itertools import combinations, combinations_with_replacement, product
from math import gcd

import numpy as np


def planes():
    return sorted(
        {tuple(sorted((a, b, a ^ b))) for a, b in combinations(range(1, 8), 2)}
    )


def wedge(P):
    a, b, _ = P
    return sum(
        (((a >> j & b >> k) ^ (a >> k & b >> j)) & 1) << i
        for i, (j, k) in enumerate(combinations(range(3), 2))
    )


def character(r, x):
    return (-1) ** ((r & x).bit_count())


def saturated(types):
    # Keep one vector per allowed character. Eliminate mod 2 in column
    # order, replacing a dependent column by half of the sum witnessing it.
    entries = [(0, 0)]
    exceptions = dict(zip((1, 2, 4), types, strict=False))
    for r in range(1, 8):
        entries.extend((r, j) for j in exceptions.get(r, (0,)))
    return orbit_sum(entries)


def orbit_sum(entries):
    B = np.array(
        [
            [character(r, g) * character(j, z) for g, z in product(range(8), repeat=2)]
            for r, j in entries
        ],
        int,
    )
    moves = []
    pivots = {}
    for i in range(len(B)):
        while True:
            x = int.from_bytes(np.packbits(B[i] & 1, bitorder="little"), "little")
            f = 1 << i
            while x and x.bit_length() in pivots:
                y, h = pivots[x.bit_length()]
                x ^= y
                f ^= h
            if x:
                pivots[x.bit_length()] = x, f
                break
            assert f >> i == 1
            q = B[[j for j in range(i + 1) if f >> j & 1]].sum(0)
            assert not np.any(q % 2)
            B[i] = q // 2
            moves.append(f)
    sums = B.reshape((-1, 8, 8)).sum(1)
    assert np.all(sums == sums[:, 0, None])
    return gcd(*map(int, sums[:, 0])), len(moves)


def synthesis(types):
    Q = []
    for a, b, c in types:
        candidates = []
        for r in range(1, 16):
            if r.bit_count() % 2 == 0:
                continue
            x = [-(r >> i & 1) for i in range(4)]
            if r.bit_count() == 3:
                x[x.index(-1)] = 1
            u = [
                x[(a & z).bit_count() % 2 + 2 * ((b & z).bit_count() % 2)]
                for z in range(8)
            ]
            assert sum(u) == -2
            candidates.append(u)
        Q.append(candidates)
    for j in product(range(8), repeat=len(types)):
        U = np.zeros((8, 8), int)
        for i, k in enumerate(j):
            U[1 << i] = Q[i][k]
        if np.any(U.sum(0) % 2):
            continue
        H = np.array([[character(r, g) for r in range(8)] for g in range(8)])
        A = H @ (1 + 4 * U)
        assert not np.any(A % 8)
        f = A // 8
        assert np.all(f.sum(0) == 1)
        allowed = dict(zip((1, 2, 4), types, strict=False))
        M = H @ f @ H
        assert all(
            not M[r, k] or k in allowed.get(r, (0,))
            for r, k in product(range(8), repeat=2)
        )
        return j
    raise AssertionError(types)


def run():
    P = planes()
    checks = []
    for n in (1, 2, 3):
        for ids in combinations_with_replacement(range(len(P)), n):
            types = [P[i] for i in ids]
            value = 0
            for plane in types:
                value ^= wedge(plane)
            d, steps = saturated(types)
            assert d == 1 + bool(value)
            check = None if value else synthesis(types)
            checks.append([ids, value, d, steps, check])
    return {
        "planes": P,
        "values": [wedge(t) for t in P],
        "checks": checks,
        "normal": normal(),
    }


def normal():
    # e_i indexes the coordinate correction added to the i-th component.
    def linear(C, r):
        return C[0] * (r & 1) ^ C[1] * ((r >> 1) & 1) ^ C[2] * (r >> 2)

    def parity(r, z):
        return (r & z).bit_count() % 2

    reps = {}
    for C in product(range(8), repeat=3):
        t = sum(parity(linear(C, r), r) << (r - 1) for r in range(1, 8))
        reps.setdefault(t, []).append(C)
    H = np.array([[character(r, g) for r in range(8)] for g in range(8)])
    cases = []
    records = {}
    quad = [
        (int(z & 6 == 6) + 2 * int(z & 5 == 5) + 4 * int(z & 3 == 3)) for z in range(8)
    ]
    for t in range(128):
        odd = t.bit_count() % 2
        C = reps[t ^ (64 * odd)][0]
        shift = [
            sum(parity(w, z) << i for i, w in enumerate(C)) ^ (quad[z] * odd)
            for z in range(8)
        ]
        F = np.zeros((8, 8), int)
        F[shift, range(8)] = 1
        allowed = np.zeros_like(F)
        for r in range(1, 8):
            for j in range(8):
                allowed[r, j] = parity(r, j) == (t >> (r - 1) & 1)
            if not odd:
                assert {linear(A, r) for A in reps[t]} == set(
                    np.flatnonzero(allowed[r])
                )
        spectrum = H @ F @ H
        assert np.array_equal(
            (spectrum != 0)[1:] & ~allowed[1:].astype(bool), np.zeros((7, 8), bool)
        )
        if odd:
            assert np.array_equal((spectrum[1:] != 0), allowed[1:])
        assert len(reps.get(t, [])) == 8 * (1 - odd)
        forbidden = 1 - allowed
        forbidden[0] = 0
        counts = H @ forbidden @ H
        assert not np.any(counts % 4)
        counts //= 4
        assert abs(counts).sum() == 70 and counts.sum() == 0 and np.all(counts)
        assert np.array_equal(H @ counts @ H, 16 * forbidden)
        cases.append([t, len(reps.get(t, [])), shift])
        if t in (0, 64):
            E = [
                (0, 0),
                *(tuple(map(int, u)) for u in zip(*allowed.nonzero(), strict=True)),
            ]
            prices = [orbit_sum(E)] + [
                orbit_sum(E[:i] + E[i + 1 :]) for i in range(1, len(E))
            ]
            assert [d for d, m in prices] == [1] + [1 + odd] * 28
            records[t] = {
                "columns": E,
                "saturation": prices,
                "signed_tags": counts.tolist(),
            }
    return {"linear": len(reps), "families": cases, "tests": records}
