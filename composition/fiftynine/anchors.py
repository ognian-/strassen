"""Sharp absolute error thresholds for quoting the price of a hidden product cycle."""

from functools import cache
from itertools import combinations

import numpy as np

from ._signs import FULL, N, bits, profiles, rows

J = np.arange(N, dtype=np.int32)
U = 1 << J


def signed(r, columns):
    return (1 - 2 * ((r >> J) & 1))[:, None] * np.array(rows(), dtype=np.int32).T[
        :, columns
    ]


def rates(V, changes):
    """Distances in units of 1/(2*(2^24-1)), all anchors in parallel per change."""
    B = (np.array(changes, dtype=np.int32)[:, None] >> J) & 1
    result = np.empty_like(B)
    for i in J:
        z = V * (1 << ((J - i) % N))[:, None]
        result[:, i] = np.max(abs((B ^ B[:, i, None]) @ z), axis=1)
    return result


def two(digit, rare):
    # A vertex interval toggle changes just the two boundary signs. Fix bit 0 positive.
    masks = [(1 << j) - (1 << i) for i, j in combinations(range(1, N + 1), 2)]
    qs = []
    for r in rare:
        assert all(rare.get(r ^ x, 1) != rare[r] for x in masks)
        qs.append(rates(digit[r], masks))
    return np.vstack(qs), [(int(r), x) for r in rare for x in masks]


def upper(Q):
    # Assign the value on each nested threshold set, then take the
    # minimum over supersets. This is the exact two-change game at all masks.
    p = Q.argsort(axis=1)
    a = np.bitwise_or.accumulate(U[p], axis=1)
    A = np.full(1 << N, FULL + 1, dtype=np.int32)
    np.minimum.at(A, a.ravel(), np.take_along_axis(Q, p, axis=1).ravel())
    A[0] = 0
    for i in range(N):
        t = A.reshape(-1, 2, 1 << i)
        np.minimum(t[:, 0], t[:, 1], out=t[:, 0])
    assert 0 < np.min(A[1:]) <= np.max(A[1:]) <= FULL
    return A


def winners(A):
    # H[k] is the first maximizing mask with k positions so far. Restrict a directed
    # walk starting at vertex 0 by adding positions in increasing order.
    size = np.zeros(1 << N, dtype=np.uint8)
    H = [0] * (N + 1)
    grid = []
    for i in range(N):
        x = 1 << i
        size[x : 2 * x] = 1 + size[:x]
        B = size[x : 2 * x]
        a = A[x : 2 * x]
        v = np.zeros(N + 1, dtype=np.int32)
        np.maximum.at(v, B, a)
        sel = np.flatnonzero(a == v[B])
        found = np.full(N + 1, x, dtype=np.int32)
        np.minimum.at(found, B[sel], sel)
        for k in range(1, i + 2):
            if v[k] > A[H[k]]:
                H[k] = x + int(found[k])
        grid.append(H[1 : i + 2])
    return grid


def minimum(V):
    # If vertex j is the closest changed predecessor, every incompatible
    # continuation costs at least this much, discounted by the distance to j+1.
    ans = []
    for j in range(N):
        f = V[j]
        b = V[(j - 1 - J[: N - 2]) % N] * f
        q = np.minimum(b, 0).T @ (1 << J[1 : N - 1][::-1])
        ans.append(int(max((q + (1 << (N - 1))) * abs(f))))
    return ans


def blocks(mask, v, limits):
    p = [1 << i for i in range(N)]
    for i in bits(mask):
        L = 1 << i
        for d in range(1, N):
            if limits[(i - d) % N] < v << (d - 1):
                break
            L |= 1 << ((i - d) % N)
        p = [g for g in p if not g & L] + [sum(g for g in p if g & L)]
    return [g for g in p if not g & 1]


def verify(a, v, digit, rare, ll):
    cnt = peak = 0
    for r, L in ll.items():
        C = blocks(a, v, L)
        peak = max(peak, len(C))
        X = [0]
        for c in C:
            X += [x | c for x in X]
        X = [x for x in X if rare.get(x ^ r, 1) != rare[r]]
        cnt += len(X)
        if not X:
            continue
        Z = rates(digit[r], X)
        M = Z[:, list(bits(a))].max(axis=1)
        if M.min() < v:
            w = np.argmin(M)
            raise AssertionError((a, v, r, X[w], M[w]))
    return cnt, peak


def panel(columns):
    rare = profiles()[2]
    digit = {r: signed(r, columns) for r in rare}
    ll = {r: minimum(V) for r, V in digit.items()}
    Q, pairs = two(digit, rare)
    A = upper(Q)
    grid = winners(A)
    records = []

    @cache
    def exact(a):
        v = int(A[a])
        cnt, peak = verify(a, v, digit, rare, ll)
        cols = list(bits(a))
        upper = np.max(Q[:, cols], axis=1)
        i = int(upper.argmin())
        assert v == upper[i]
        records.append([a, v, cnt, peak, *pairs[i]])
        return v

    limits = [[exact(a) for a in m] for m in grid]
    # Compare equally spaced anchors at every divisor of the length.
    uniform = []
    for step in (24, 12, 8, 6, 4, 3, 2, 1):
        m = max(
            (sum(1 << i for i in range(t, N, step)) for t in range(step)),
            key=lambda b: A[b],
        )
        uniform.append([N // step, m, exact(m)])
    return {
        "columns": columns,
        "pairs": len(pairs),
        "steps": limits,
        "masks": grid,
        "certificates": records,
        "uniform": uniform,
    }


def run(times, inputs):
    return [panel([3, 15]), panel(list(range(16)))]
