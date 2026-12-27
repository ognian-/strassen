"""What is left of a cyclic reflection-odd signal after lower marginals?"""

from functools import cache
from itertools import combinations
from math import prod
from time import perf_counter

import numpy as np
from sympy import Matrix

from ._ulamsites import counts, primes, rings
from .ulamfreq import BANDS
from .ulamrank import diagrams, smith


def mask(t):
    return sum(1 << i for i in t)


@cache
def incidence(m):
    subsets = tuple(combinations(range(2 * m), m))
    rows = tuple(combinations(range(2 * m), m - 1))
    return subsets, Matrix([[int(set(y) <= set(t)) for t in subsets] for y in rows])


def offset_map(m):
    """Check the closed affine offset against every legal positive representative."""
    b = {}
    n = 2 * m
    for start in range(1, 2**n + 1):
        bits = []
        z = start
        for j in range(n):
            if z & 1:
                bits.append(j)
                z = 3 * z + 1
            z >>= 1
        if len(bits) == m:
            beta = (z << n) - start * 3**m
            assert beta == sum(2**j * 3 ** (m - 1 - i) for i, j in enumerate(bits))
            b[tuple(bits)] = beta
    return b


def rotate(t, n, start=0, sign=1):
    return tuple(sorted((i * sign - start) % n for i in t))


def offsets(m, subsets):
    b = offset_map(m)
    return Matrix([[b[rotate(t, 2 * m, s)] for t in subsets] for s in range(2 * m)])


@cache
def orbit_matrix(m, S):
    n = 2 * m

    def rep(t):
        return min(rotate(t, n, j) for j in range(n))

    orbits = [rep(t) for t in S]
    pairs = []
    for t in sorted(set(orbits)):
        u = rep(rotate(t, n, 0, -1))
        if t < u:
            pairs.append((t, u))
    H = Matrix([[int(t == a) - int(t == b) for a, b in pairs] for t in orbits])
    return orbits, pairs, H


def readings(S, m):
    def row(d, t):
        bits = set(t)
        return prod(int(a in bits) - int(b in bits) for a, b in d)

    return Matrix([[row(d, t) for t in S] for d in diagrams(m)])


def basis(m):
    """Short primitive signed orbit combinations. Independently certified by unit minors."""
    if m == 3:
        return Matrix([[1]])
    if m == 4:
        return Matrix.zeros(2, 0)
    if m == 5:
        return Matrix(
            [
                [0, 0, 0, 0, 0, 0, 0, 1, -1, -1],
                [1, 0, 0, -1, 0, -1, 0, 0, 0, 0],
                [0, 0, 0, 1, -1, -1, -1, 0, -1, 1],
                [1, -1, -1, 0, 0, 1, 0, -1, -1, 0],
            ]
        ).T
    raise ValueError(m)


def dimension(m):
    # Signed average over the dihedral group on m- and (m-1)-subsets.
    n = 2 * m

    def fixed(start, sign):
        unseen = set(range(n))
        f = [1] + [0] * m
        while unseen:
            i = min(unseen)
            t = 0
            while i in unseen:
                t += 1
                unseen.remove(i)
                i = (start + sign * i) % n
            for j in range(m, t - 1, -1):
                f[j] += f[j - t]
        return f[m] - f[m - 1]

    d = sum(s * fixed(j, s) for j in range(n) for s in (1, -1))
    assert d % (2 * n) == 0
    return d // (2 * n)


def short(K):
    """Enumerate all signed vectors through the basis radius using a unit projection."""
    if not K.cols:
        return None, []
    pivots = next(
        x for x in combinations(range(K.rows), K.cols) if abs(K[x, :].det()) == 1
    )
    Q = K * K[pivots, :].inv()
    n = int(max(sum(map(abs, col)) for col in K.columnspace()))
    grid = np.indices([2 * n + 1] * K.cols).reshape(K.cols, -1).T - n
    v = grid @ np.array(Q.T, dtype=int)
    cost = np.abs(v).sum(axis=1)
    out = {}
    for j in range(1, n + 1):
        a = v[cost == j]
        if len(a):
            out[j] = [len(a) // 2, Matrix(v[(cost > 0) & (cost <= j)]).rank()]
    return pivots, out


def character(m):
    n = 2 * m
    S, D = incidence(m)
    O, P, H = orbit_matrix(m, S)
    B = offsets(m, S)
    assert (B * H).is_zero_matrix
    K = basis(m)
    G = D * H
    compressed = Matrix(sorted({tuple(row) for row in G.tolist()}))
    assert (G * K).is_zero_matrix and K.cols == dimension(m) == H.cols - len(
        smith(compressed)
    )
    # A unit subminor of K saturates the abstract kernel.
    pivots, radii = short(K)
    V = H * K
    R = readings(S, m)
    line = Matrix([[prod(t) for t in S]])
    assert (D * R.T).is_zero_matrix
    # The union of the complement of an orbit representative reads its
    # coordinate up to sign on a difference of two equal-mass populations.
    U = []
    for j in pivots or []:
        cells = tuple(sorted(set(range(n)).difference(P[j][0])))
        row = Matrix([[int(bool(set(cells) & set(t))) for t in S]])
        assert row * V == -K[j, :]
        U.append(cells)
    return {
        "cyclic": len(set(O)),
        "odd_pairs": P,
        "lower_smith": smith(compressed),
        "odd_kernel": [[int(v) for v in x] for x in K.T.tolist()],
        "cost_vs_count_and_cumulative_rank": radii,
        "union_menu": U,
        "matching_smith": smith(R * V),
        "planned_line_product": list(map(int, line * V)),
        "matching_replies": [[int(v) for v in x] for x in (R * V).tolist()]
        if K.cols
        else [],
    }


def panels(r, h, c, p):
    n = 8 * r // h
    a = (2 * r - 1) ** 2 + c
    labels = np.arange(a, a + 8 * r).reshape(n, h)
    yield "prime", p[labels]
    q = (h & -h).bit_length() - 1
    assert q >= 2
    z = labels
    for bit in range(q + 4):
        for name in (["third"] if bit == 2 else []) + (
            [str(bit - q)] if bit >= q else []
        ):
            yield "digit" + name, (labels >> bit) & 1
            yield "shortcut" + name, z & 1
        z = (z + (z & 1) * (2 * z + 1)) >> 1


def census(a, b, m, c, p):
    n = 2 * m
    S, _ = incidence(m)
    O, P, H = orbit_matrix(m, S)
    masks = np.array(list(map(mask, S)))
    flags = np.array(H, dtype=int)
    reverse = [S.index(rotate(t, n, 0, -1)) for t in S]
    result = {}
    samples = {}
    for r, h in rings(a, b, m):
        for key, bits in panels(r, h, c, p):
            hist, rr = result.setdefault(key, np.zeros((2, 1 << n), dtype=np.int64))
            raw = counts(bits)
            if key in ("digit0", "shortcut0"):
                assert sum(raw[j] for j in (mask(range(i, n, 2)) for i in [0, 1])) == h
            hist += raw
            # Rewalk the physical ring from label a in the opposite direction.
            rr += counts(np.roll(bits.ravel()[::-1], 1).reshape(n, h))
            ids = samples.setdefault(key, {})
            # Keep one physical source per occupied oriented orbit.
            if len(ids) < len(set(O)):
                words = (1 << np.arange(n)) @ bits
                for j in np.flatnonzero(raw[masks]):
                    t = O[j]
                    if t not in ids:
                        site = int(np.flatnonzero(words == masks[j])[0])
                        ids[t] = (r, site + 1, S[j])
    out = {}
    for name, (hist, rr) in result.items():
        v = hist[masks]
        sig = v @ flags
        assert np.array_equal(rr[masks] @ flags, -sig)
        assert np.array_equal(v[reverse] @ flags, -sig)
        assert np.array_equal(v[reverse] @ flags[reverse], sig)

        def totals(t, v=v):
            return sum(int(z) for z, rp in zip(v, O, strict=True) if rp == t)

        pairs = np.array([[totals(u), totals(w)] for u, w in P])
        assert np.array_equal(sig, pairs[:, 0] - pairs[:, 1])
        K = basis(m)
        present = pairs.min(axis=1) > 0
        # Both sides must occur among physical cyclic classes for a signed
        # ambiguity supported there. Multiplicities are checked separately.
        lost = (
            K[np.flatnonzero(~present).tolist(), :].rank()
            if K.cols and not all(present)
            else 0
        )
        realized = []
        for j in range(K.cols):
            costs = np.abs(np.array(K[:, j], dtype=int))
            if np.all(pairs >= costs):
                realized.append(j)
        out[name] = {
            "masks": {int(j): int(hist[j]) for j in np.flatnonzero(hist)},
            "weight": int(v.sum()),
            "pairs": pairs.tolist(),
            "signal": sig.tolist(),
            "kernel_tests": list(map(int, Matrix([sig.tolist()]) * K)),
            "supported_rank": K.cols - lost,
            "basis_witnesses": realized,
            "physical_orbits": {
                "".join(map(str, t)): val for t, val in sorted(samples[name].items())
            },
        }
    return out


def run(times, inputs):
    result = {"dimension": [dimension(m) for m in range(1, 17)]}
    p = primes((2 * BANDS[-1][1] + 1) ** 2 + 1)
    for m in (3, 4, 5):
        stamp = perf_counter()
        block = character(m)
        block["data"] = {
            f"{a}/{c}": census(a, b, m, c, p) for a, b in BANDS for c in (1, 2)
        }
        result[str(m)] = block
        times[str(m)] = perf_counter() - stamp
    return result
