"""Retain every old calibration while locating three mutually disjoint repair cuts."""

from collections import Counter, defaultdict
from itertools import combinations

from ..sixtyfour.pivotodd import inputs, np, past
from ._write import emit


def row_choices(n, H, R, I):
    F = past(64, "pivotfunds")[n][1][1]
    assert len(F) == 3
    K = np.array([np.array([a for i, a in v]) @ H[[i for i, a in v]] for v in F])
    y = K[0, I] @ np.array([1, -1, 1, 1])
    assert abs(y) == 2
    return F, K, y // 2


def four(A, I, y, avail):
    for rows in combinations(range(len(y)), 4):
        S = A[list(rows)][:, I]
        if np.array_equal(S.T @ S, 4 * np.eye(4, dtype=int)):
            break
    else:
        raise AssertionError
    X = S.T @ A[list(rows)]
    old = S.T @ y[list(rows)]
    assert np.array_equal(old, 2 * np.array([1, -1, 1, 1]))
    R = 4 * A - A[:, I] @ X
    assert np.array_equal(A[:, I] @ old, 4 * y)

    def pack(v):
        return sum(int(x) << (9 * j) for j, x in enumerate(v))

    cols = {i: pack(R[:, i]) for i in avail}
    pairs = defaultdict(list)
    for i, j in combinations(avail, 2):
        for v in [1, -1]:
            x = cols[i] + v * cols[j]
            pairs[x].append((i, j, 1, v))
            pairs[-x].append((i, j, -1, -v))
    solutions = {}
    for x, U in pairs.items():
        for i, j, a, b in U:
            for k, l, c, d in pairs[-x]:
                if not j < k:
                    continue
                V = {i: a, j: b, k: c, l: d}
                prev = old - X[:, list(V)] @ list(V.values())
                if (prev % 4).any():
                    continue
                V.update((i, int(x // 4)) for i, x in zip(I, prev) if x)
                assert np.array_equal(A[:, list(V)] @ list(V.values()), y)
                mask = sum(1 << j for j in V)
                solutions[mask] = sorted(V.items())
    return solutions


def disjoint(S, n):
    if not n:
        return []
    for i, x in enumerate(S):
        Q = disjoint([t for t in S[i + 1 :] if not x & t], n - 1)
        if Q is not None:
            return [x, *Q]


def run():
    n, H, R, _cols, C, I, y, avail = next(q for q in inputs() if q[0] == 26)
    F, K, u = row_choices(n, H, R, I)
    A = np.vstack([C, K])
    Y = np.r_[y, [u] * 3]
    D = four(A, I, Y, avail)
    ans = {}
    for k in (2, 3, 4, 5, 6):
        L = disjoint(list(D), k)
        if L is None:
            break
        ans[str(k)] = [D[v] for v in L]
    print(F, I, len(D), Counter(len(t) for t in D.values()), ans.keys(), flush=True)
    return {"F": F, "I": I, "kernel": list(D.values()), "answers": ans}


if __name__ == "__main__":
    emit(run)
