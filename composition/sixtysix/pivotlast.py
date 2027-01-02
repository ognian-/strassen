"""Nine rational lifts still force half-integers on the old positions."""

from ..sixtyfour.pivotodd import inputs, np, past
from ._write import emit


def run():
    _, _H, _P, _T, C, I, _y, J = next(r for r in inputs() if r[0] == 26)
    supports = past(66, "pivotrank")["survivors"]
    out = []
    for z in supports:
        M = C[:, I + [J[t] for t in z]]
        # exact two-dimensional nullspace witness
        A = np.c_[M % 101, np.zeros((len(M), 1), dtype=int)]
        leads = []
        for j in range(10):
            i = len(leads)
            w = next((k for k in range(i, len(A)) if A[k, j]), None)
            if w is None:
                continue
            A[[i, w]] = A[[w, i]]
            A[i] = A[i] * pow(int(A[i, j]), -1, 101) % 101
            R = A[i].copy()
            A = (A - A[:, j, None] * R) % 101
            A[i] = R
            leads.append(j)
        free = [j for j in range(10) if j not in leads]
        assert len(free) == 2
        B = np.zeros((10, 2), dtype=int)
        B[free] = np.eye(2, dtype=int)
        B[leads] = -A[:8, free]
        B = (B * 2 + 50) % 101 - 50
        assert np.all(M @ B == 0)
        live = all(x or y for x, y in B[4:])
        shared = [i for i, (x, y) in enumerate(B[:4]) if not x and not y]
        out.append([z, B.tolist(), live, shared])
    print([(a, b, c) for a, _, b, c in out])
    return out


if __name__ == "__main__":
    emit(run)
