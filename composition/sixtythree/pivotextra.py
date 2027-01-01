"""An extra Walsh reading from the returning row and the residual pair test."""

from collections import Counter, defaultdict
from itertools import combinations, product

from ..sixtytwo.pivotspare import key
from ._write import emit
from .pivotmeet import Q, decode, np, pair, past, sign_tables, walsh


def test(n, H, marks, newrow):
    p = past(61, "pivotmixed")["masks"][n]
    _, R, Y, _ = past(63, "pivotpaired")["mixed"][n]
    rr, cc = p["groups"]
    occupied = [
        {k for i, j, w in rows for k in marks(s, i, j)}
        for s, rows in enumerate((rr, cc))
    ]
    I = R[0][0][:4]
    new = [
        I + [i for i, t in newrow],
        [Q(1)] + [Q(0)] * 6,
        [Q(0)] * 4 + [Q(t) for i, t in newrow],
    ]
    assert len(set(new[0])) == 7 and not set(new[0][4:]) & occupied[0]
    for i, j, w in cc:
        v = H[:, marks(1, i, j)] @ np.array(w)
        assert v[I[0]] == sum(t * v[a] for a, t in newrow)
    D = decode(Y[0])
    assert pair(H, new, D) == [[-1, -1], [-1, -1]]
    J = D[0][:4]
    available = sorted(set(range(256)) - occupied[1])
    C = np.array([np.array(w) @ H[marks(0, i, j)] for i, j, w in rr])
    base = [
        [(i, j) for i, j, w in rr].index(tuple(e[:2]))
        for _, e, _, _ in p["tests"][1][2]
    ]
    S = C[base][:, J]
    X = S.T @ C[base]
    d = int(X[0, J[0]])
    assert np.array_equal(X[:, J], d * np.eye(4, dtype=int))
    report = []
    for row in R:
        K, a, b = decode(row)
        f = np.asarray(list(map(int, b))) @ H[K]
        A = np.vstack([C, f])
        outside = d * A - A[:, J] @ X
        classes = defaultdict(list)
        for k in available:
            classes[key(outside[:, k])].append(k)
        assert () not in classes
        size = Counter(map(len, classes.values()))
        assert max(size) <= 4
        fours = []
        for U in classes.values():
            if len(U) < 4:
                continue
            u = next(k for k, t in enumerate(outside[:, U[0]]) if t)
            rows = [[Q(int(X[i, j]), int(outside[u, j])) for j in U] for i in range(4)]
            assert all(max(Counter(r).values()) >= 3 for r in rows)
            fours.append([U, [list(map(str, r)) for r in rows]])
        pairs = []
        for U in classes.values():
            for i, j in combinations(U, 2):
                u = next(k for k, t in enumerate(outside[:, i]) if t)
                a, b = key([outside[u, j], -outside[u, i]])
                x = [Q(int(r), d) for r in X[:, i] * a + X[:, j] * b]
                pairs.append([i, j, x])
        directions = Counter(tuple(key([int(v * d) for v in x])) for i, j, x in pairs)
        assert all(sum(v != 0 for v in mask) <= 2 for mask in directions)
        report.append([sorted(size.items()), sorted(directions.items()), fours])
    return [n, newrow, report]


def run():
    T = sign_tables()
    H = walsh(256)

    def marks(s, i, j):
        return [16 * a + b for a, b in product(T[s][i], T[s][j])]

    return [
        test(n, H, marks, newrow)
        for n, newrow in [
            (19, [(82, -1), (111, 1), (146, 1)]),
            (23, [(46, -1), (70, -1), (199, -1)]),
            (26, [(46, -1), (79, 1), (198, 1)]),
        ]
    ]


if __name__ == "__main__":
    emit(run)
