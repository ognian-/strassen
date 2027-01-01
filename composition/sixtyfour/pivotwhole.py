"""Simultaneous rank-one tests on old and spare positions after saturation."""

from collections import Counter
from itertools import product

from ._write import emit
from .pivotodd import inputs, past


def family(C, I, y):
    # Return primitive equations with odd pivots, target is last column.
    A = {}
    for i, c in enumerate(C):
        v = [c[x] for x in I] + [y[i]]
        for k, r in A.items():
            if v[k]:
                v = [r[k] * x - v[k] * z for x, z in zip(v, r)]
        if not any(v):
            continue
        while all(x % 2 == 0 for x in v):
            v = [x // 2 for x in v]
        j = next(k for k, x in enumerate(v) if x % 2)
        assert j < len(I)
        A[j] = v
    return A


def test(A, N, t, p):
    rows = []
    for b in product(range(p), repeat=N - len(A)):
        it = iter(b)
        w = [0 if i in A else next(it) for i in range(N)]
        for k, r in reversed(A.items()):
            w[k] = (t * r[-1] - sum(x * z for x, z in zip(w, r))) * pow(r[k], -1, p) % p
        rows.append(w)
    return rows


def feasible(A, N, p):
    H = test(A, N, 0, p)
    V = test(A, N, 1, p)
    # Componentwise ad=bc at every address including the original four.
    squares = {tuple(x * y % p for x, y in zip(a, b)) for a in H for b in H}
    for t in V:
        if [x % 2 for x in t[4:]] != [1, 1, 1] + [0] * (N - 7):
            continue
        for z in V:
            if tuple(x * y % p for x, y in zip(t, z)) in squares:
                return True
    return False


def run():
    _n, _H, _rows, _cols, C, I, y, _avail = next(q for q in inputs() if q[0] == 26)
    _, U = past(64, "pivotlift")
    out = []
    raw = C.tolist()
    for S, K in U:
        A = family(raw, I + S, y.tolist())
        N = len(I + S)
        assert N - len(A) <= 3
        k = next((p for p in (2, 4) if not feasible(A, N, p)), None)
        out.append([S, len(A), k])
    print(Counter((s, k) for S, s, k in out), flush=True)
    return out


if __name__ == "__main__":
    emit(run)
