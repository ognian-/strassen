"""A carry demanded by simultaneous pins and priced one-loss service."""

from collections import Counter
from itertools import combinations, product
from math import prod

import numpy as np
from sympy import Matrix, eye

from ..fiftyfour.common import past
from ..fiftyfour.wirecarry import corrected, letters
from ..fiftyfour.wireminimal import quadratic, rank

SHAPES = (
    (2,) * 7,
    (2, 2, 2, 3, 3, 3),
    (2, 2, 2, 2, 4, 4),
    (2, 3, 3, 4, 4),
    (3, 3, 3, 3, 4),
    (2, 2, 6, 6, 6),
)


def params(m):
    v = sum(m)
    r = 1 + v + sum(x * y for x, y in combinations(m, 2))
    a, h = divmod(prod(x + 1 for x in m), r)
    return r, a, h


def shapes():
    assert all(params([x - 1 for x in t])[1] >= 4 for t in SHAPES)

    def visit(prefix, remaining):
        yield prefix
        for x in range(prefix[-1] if prefix else 1, remaining + 1):
            yield from visit(prefix + [x], remaining - x)

    records = []
    for m in visit([], 13):
        if not any(
            len(m) >= len(t) and all(x <= y + 1 for x, y in zip(t, m[-len(t) :]))
            for t in SHAPES
        ):
            continue
        r, a, h = params(m)
        if h >= 14 and r - h >= sum(m):
            records.append([[x + 1 for x in m], r, a, h, r - h])
    assert min(t[-1] for t in records) == 12
    return records


def source():
    panel = past(54, "wirebinary")
    T = panel["last"]
    W = np.array(list(product(range(2), repeat=10)))
    A = quadratic(W)
    checks = []
    for row in panel["batches"]:
        checks.append(corrected(A[:, row]))
    assert checks == panel["records"]
    assert sorted([i for h in panel["batches"] for i in h] + T) == list(range(1024))
    X = W[T]
    M = A[:, T]
    g = np.array([1, 1, 1, 1, 3, 3, 3, 1, 0, 0])
    c = (X @ g - 3) // 7
    assert np.array_equal(49 * c, 7 * (X @ g - 3))
    assert rank(M[:, :14]) == 13 and rank(np.vstack([M[:, :14], c[:14]])) == 14
    assert all(rank(np.delete(M[:, :14], i, axis=1)) == 13 for i in range(14))
    B = []
    for i in range(len(A)):
        if rank(M[[*B, i]]) > len(B):
            B.append(i)
    C = np.vstack([M[B], c])
    assert rank(C) == 16 and rank(M) == 15
    extras = [u for i, u in enumerate(M) if i not in B]
    records = [i for i in range(len(M)) if i not in B]
    for i in range(10):
        h = g.copy()
        h[i] = (-h[i]) % 7
        U = X.copy()
        U[:, i] = 1 - U[:, i]
        z = U @ h + (g[i] - 3) % 7
        assert (z % 7 == 0).all()
        if not any(np.array_equal(z // 7, u) for u in extras):
            extras.append(z // 7)
            records.append(-i - 1)
    return (
        C,
        np.stack(extras),
        {
            "basis": B,
            "supplement": records,
            "records": T,
            "ordinary": len(checks),
            "lift": corrected(C),
            "levels": letters(((2, 2, 2),)),
        },
    )


def kernel(U, p):
    X = U.copy() % p
    r = 0
    pivots = []
    for j in range(X.shape[1]):
        locations = np.flatnonzero(X[r:, j])
        if not len(locations):
            continue
        z = r + locations[0]
        X[[r, z]] = X[[z, r]]
        X[r] = (X[r] * pow(int(X[r, j]), -1, p)) % p
        col = X[:, j].copy()
        col[r] = 0
        X = (X - col[:, None] * X[r]) % p
        pivots.append(j)
        r += 1
    free = [j for j in range(X.shape[1]) if j not in pivots]
    assert len(free) in (1, 2)
    for v in product(range(p), repeat=len(free)):
        if next((a for a in v if a), 0) != 1:
            continue
        h = np.zeros(X.shape[1], dtype=int)
        h[free] = v
        h[pivots] = (-X[:r, free] @ np.array(v)) % p
        assert not (U @ h % p).any()
        yield h


def minimal(masks):
    out = []
    for h in sorted(set(masks), key=int.bit_count):
        if not any(u & h == u for u in out):
            out.append(h)
    return out


def paid(C, V):
    D = Matrix(C)
    assert abs(D.det()) == 6
    coeff = np.array(6 * Matrix(V) * D.inv(), dtype=int)
    assert np.array_equal(coeff @ C, 6 * V)

    def mask(vec):
        return sum(1 << int(i) for i in np.flatnonzero(vec))

    unique = [
        mask(
            [
                v and all(w % v == 0 for w in row) and 6 % v == 0
                for v, row in zip(col, coeff)
            ]
        )
        for col in coeff.T
    ]
    direct = [mask(abs(col) == 1) for col in coeff.T]
    unlocked = {}
    inside = {}
    outside = {}
    for p in (2, 3):
        unlocked[p] = mask((coeff % p != 0).any(1))
        inside[p] = minimal(mask(col % (p * p)) for col in coeff.T)
        outside[p] = minimal(
            mask((V @ h) % p)
            for i in range(16)
            for h in kernel(np.delete(C, i, axis=0), p)
        )
        assert unlocked[p] == mask(V @ next(kernel(C, p)) % p)
    # Every nonzero one-row minor has magnitude <=21.
    assert abs(coeff).max() == 21
    conditions = minimal(
        mask(col % p) for col in coeff.T for p in (5, 7, 11, 13, 17, 19, 23)
    )
    forced = sorted(m.bit_length() - 1 for m in conditions if m.bit_count() == 1)
    assert forced == [36, 37]
    rest = [i for i in range(len(V)) if i not in forced and V[i].any()]
    hist = []
    witnesses = {}
    for count in range(len(rest) + 1):
        summary = Counter()
        for extra in combinations(rest, count):
            I = tuple(sorted([*forced, *extra]))
            H = sum(1 << i for i in I)
            if not all(m & H for m in conditions):
                continue
            if not all(
                m & H
                for p in (2, 3)
                for m in (outside if unlocked[p] & H else inside)[p]
            ):
                continue
            charge = sum(not m & H for m in unique)
            strong = all((unlocked[p] & H).bit_count() >= 2 for p in (2, 3))
            actual = sum(not m & H for m in direct)
            summary[strong, charge, actual] += 1
            witnesses.setdefault((strong, charge), I)
        hist.append([len(forced) + count, sorted(summary.items())])
        if any(k[0] and k[1] == 0 for k in summary):
            break
    return hist, witnesses, coeff


def recover(U):
    # Integral Euclidean row elimination, retaining all coefficient operations.
    M = Matrix(U)
    P = M.row_join(eye(M.rows))
    for j in range(M.cols):
        for i in range(j + 1, M.rows):
            while P[i, j]:
                P[j, :] -= (P[j, j] // P[i, j]) * P[i, :]
                P.row_swap(i, j)
        assert abs(P[j, j]) == 1
        P[j, :] *= P[j, j]
        for i in range(j):
            P[i, :] -= P[i, j] * P[j, :]
    L = P[: M.cols, M.cols :]
    assert L * (49 * M) == 49 * eye(M.cols)
    return L


def run(times, inputs):
    C, V, proof = source()
    hist, witnesses, A = paid(C, V)
    full = []
    for charged in (1, 0):
        I = witnesses[True, charged]
        U = np.vstack([C, V[list(I)]])
        heights = []
        for j in range(len(U)):
            L = recover(np.delete(U, j, 0))
            heights.append(int(max(map(abs, L))))
        # Determine exactly how many supplements the erased basis row needs.
        service = []
        for j in range(len(C)):
            for i in I:
                if A[i, j] and 6 % A[i, j] == 0 and not (A[i] % A[i, j]).any():
                    r = A[i, j]
                    d = -A[i] // r
                    d[j] = 0
                    assert np.array_equal(d @ C + (6 // r) * V[i], C[j])
                    service.append([j, [i], [int(6 // r)], d.tolist()])
                    break
            else:
                options = []
                for i, k in combinations(I, 2):
                    for a, b in product(range(-6, 7), repeat=2):
                        row = a * A[i] + b * A[k]
                        if row[j] == 6 and not (row % 6).any():
                            d = -row // 6
                            d[j] = 0
                            assert np.array_equal(d @ C + a * V[i] + b * V[k], C[j])
                            options.append(
                                [max(abs(a), abs(b)), j, [i, k], [a, b], d.tolist()]
                            )
                service.append(min(options)[1:])
        assert sum(len(v[1]) > 1 for v in service) == charged
        full.append([I, heights, service])
    return {
        "small": shapes(),
        "proof": proof,
        "rows": C.tolist(),
        "extras": V.tolist(),
        "minors": A.tolist(),
        "prices": hist,
        "certificates": full,
    }
