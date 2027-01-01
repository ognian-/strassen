"""Return the loss count to the fixed degree-zero receiver and Jones supplements."""

from fractions import Fraction as Q
from functools import cache
from itertools import combinations
from math import comb

import numpy as np

SUPPORTS = list(combinations(range(8), 4))
ROLES = [
    (a, b, c, d)
    for a in range(8)
    for b in range(8)
    if b != a
    for c, d in combinations(sorted(set(range(8)) - {a, b}), 2)
]
PRIMES = (7, 23, 31)


def labels(text):
    return [tuple(map(int, z)) for z in text.split()]


FIXED = labels(
    "0567 6714 0236 5146 0526 7412 4201 6015 4067 2637 4501 "
    "3614 0745 5614 0746 4207 0723 1704 2167 3504 6417"
)
LAST = labels("5217 3725")
FIRST = labels("2605 3517 6305 3401 3215 5246 4107")


@cache
def base():
    w = np.array(
        [[len(set(x) & set(y)) for x in SUPPORTS] for y in SUPPORTS], dtype=np.int64
    )
    pair = (w * (w - 1)) // 2
    eye = np.eye(70, dtype=np.int64)
    B = eye + pair + 1
    d = 34937
    alpha = Q(-1, 7)
    beta = Q(36, 217)
    gamma = (Q(1, 161) - 1 - 90 * alpha - 140 * beta) / 70
    coeff = [v * d for v in (alpha, beta, gamma)]
    assert all(v.denominator == 1 for v in coeff)
    i, j, k = map(int, coeff)
    L = d * eye + i * pair + j * w + k
    assert np.array_equal(L @ B, d * eye)
    return B, d, L


def roles(rows):
    return np.array(
        [
            [int(a in S and (b in S or (c in S and d in S))) for S in SUPPORTS]
            for a, b, c, d in rows
        ],
        dtype=np.int64,
    )


def null(A, p):
    A = A.copy() % p
    piv = []
    for j in range(A.shape[1]):
        k = len(piv)
        h = np.flatnonzero(A[k:, j])
        if not len(h):
            continue
        A[[k, k + h[0]]] = A[[k + h[0], k]]
        A[k] = (A[k] * pow(int(A[k, j]), -1, p)) % p
        z = A[:, j].copy()
        z[k] = 0
        A = (A - z[:, None] * A[k]) % p
        piv.append(j)
    free = sorted(set(range(A.shape[1])) - set(piv))
    N = np.zeros((len(free), A.shape[1]), dtype=np.int64)
    N[:, free] = np.eye(len(free), dtype=np.int64)
    N[:, piv] = -A[: len(piv), free].T % p
    return N


def except_primes(g):
    h = g.copy()
    h[h == 0] = -1
    for p in PRIMES:
        while np.any(h % p == 0):
            h[h % p == 0] //= p
    return h != 1


def losses(rows, one=False):
    """Report all failing pairs, separated by the reason for failure."""
    B, d, L = base()
    H = roles(rows)
    A = np.vstack([B, H])
    checks = {}
    R = np.column_stack([H @ L, -d * np.eye(len(rows), dtype=np.int64)])
    assert not (R @ A).any() and np.max(np.abs(R)) < 10**7
    x, y = np.triu_indices(len(A), 1)
    fail = np.zeros(len(x), dtype=bool)
    for p in PRIMES:
        N = null(A.T, p)
        assert not (N @ A % p).any() and len(N) == len(rows)
        assert N.any(axis=0).all()
        if one:
            continue
        u = N[np.argmax(N != 0, axis=0), np.arange(len(A))]
        V = N * np.array([pow(int(v), -1, p) for v in u]) % p
        bad = np.all(V[:, x] == V[:, y], axis=0)
        fail |= bad
        checks[str(p)] = int(bad.sum())
    if one:
        assert not except_primes(np.gcd.reduce(R)).any()
        return {"losses": len(A)}
    g = np.zeros(len(x), dtype=np.int64)
    for a, b in combinations(range(len(rows)), 2):
        g = np.gcd(g, R[a, x] * R[b, y] - R[a, y] * R[b, x])
    other = except_primes(g)
    fail |= other
    checks["other"] = int(other.sum())
    counts = {
        str(int(u)): int(v)
        for u, v in zip(*np.unique(g, return_counts=True), strict=True)
    }
    return {
        "losses": comb(len(A), 2),
        "bad": np.stack([x[fail], y[fail]], axis=1).tolist(),
        "causes": checks,
        "minor_gcd": counts,
    }


def singletons():
    K = null(base()[0], 7)
    A = roles(FIXED) @ K.T % 7
    H = roles(ROLES) @ K.T % 7
    lam = null(A.T, 7)
    assert lam.shape == (1, 21) and lam.all()
    # Coefficients in a basis on the first twenty positions.
    M = np.column_stack([A[:20].T, np.eye(20, dtype=np.int64)])
    inv = -null(M, 7)[:, :20].T % 7
    assert np.array_equal((A[:20].T @ inv) % 7, np.eye(20))
    v = np.column_stack([H @ inv.T, np.zeros(len(H), dtype=np.int64)])
    v = v * np.array([pow(int(a), -1, 7) for a in lam[0]]) % 7
    single = (v[:, None, :] == v[:, :, None]).sum(axis=1) == 1
    sizes = single.sum(axis=1)
    assert sizes.max() == 4
    large = np.flatnonzero(sizes == 4)
    assert len(large) == 4
    assert single[large, 12].sum() == 3
    return {
        "frequencies": np.bincount(sizes).tolist(),
        "largest": [(ROLES[k], np.flatnonzero(single[k]).tolist()) for k in large],
    }


def run():
    assert set(FIXED + LAST + FIRST).issubset(ROLES)
    deficient = [len(null(base()[0], p)) for p in PRIMES]
    assert deficient == [20, 1, 7]
    one = losses(FIXED, True)
    hard = losses(FIXED + LAST)
    assert not hard["bad"]
    middle = []
    covered = set()
    for r in FIRST:
        row = losses(FIXED + [r])
        unsafe = {i for pair in row["bad"] for i in pair}
        safe = set(range(91)) - unsafe
        assert set(range(70)) <= safe
        middle.append([r, sorted(safe - set(range(70)))])
        covered.update(safe)
    assert len(covered) == 91
    late = [losses(FIXED + [r]) for r in LAST]
    a, b = ({tuple(pair) for pair in row["bad"]} for row in late)
    # Loss of the newly installed reading is covered by the original single-loss proof.
    assert not (a & b or any(91 in pair for pair in a | b))
    return {
        "deficiencies": deficient,
        "anchors": FIXED,
        "spares": LAST,
        "single_loss": one,
        "fixed": hard,
        "distribution": singletons(),
        "after_first": middle,
        "after_second": late,
    }
