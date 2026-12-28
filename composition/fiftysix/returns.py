"""LVI. Weighted link edits, all restrictions, and dual Veronese support."""

from functools import cache
from itertools import combinations, permutations, product

from sympy import Matrix, diag, eye, kronecker_product, zeros
from sympy import Rational as Q

from ..fiftyfive.threeframes import rational
from ..fiftyfour._veronese import J, index, sections


def power(S):
    for k in range(len(S) + 1):
        yield from combinations(S, k)


@cache
def links(h, E):
    x = tuple(range(1, h + 1))
    y = (2, 6, 3) if h == 3 else (1, 4, 9, 16)
    a = [Q(v, u) for u, v in zip(x, y, strict=True)]
    R = [diag(1, t) for t in a]
    A = eye(h)
    C = eye(h)
    for i, j, z in E:
        A[j, i] = z
        C[i, j] = -z * (y[j] - a[j] * x[i]) / (y[j] - y[i])
    U = {(0, 1): eye(h), (1, 0): eye(h)} | {(u, 1): A[:, j] for j, u in enumerate(x)}
    V = {(-1, 0): eye(h), (0, 1): eye(h)} | {(-1, v): C[:, j] for j, v in enumerate(y)}
    L, B = sections(R, U, V)
    d = L.det()
    count = sum(B.values())
    if not d or count > 6 * h:
        return None, {
            "det": str(d),
            "ranks": count,
            "bad": [
                [x, y, b]
                for (x, y), b in B.items()
                if x[0] and x[1] and y[0] and y[1] and b
            ],
        }
    G = L.inv()
    M = {}
    for (u, v), size in B.items():
        S = G.extract(index(V, h, v), index(U, h, u))
        assert S.rank() == size
        if not size:
            continue
        X = Matrix(u)
        Y = Matrix(v)
        W = Matrix.vstack(*[(R[j].T * J * Y) * V[v][j, :] for j in range(h)])
        N = Matrix.vstack(*[(J * X) * U[u][j, :] for j in range(h)])
        M[tuple(X * Y.T)] = (
            kronecker_product(eye(2), W) * S * kronecker_product(eye(2), N).T
        )
    for i, r in enumerate(R):
        w = eye(2 * h)[2 * i : 2 * i + 2, :]
        n = r.inv().T * w
        M[tuple(r.T)] = w.reshape(4 * h, 1) * n.reshape(1, 4 * h)
    for i, j in product(range(2), repeat=2):
        T = zeros(4 * h)
        T[2 * h * i : 2 * h * (i + 1), 2 * h * j : 2 * h * (j + 1)] = eye(2 * h)
        assert T == sum((s[2 * i + j] * Z for s, Z in M.items()), zeros(4 * h))

    def rows(I):
        return [2 * i + k for k in (0, 1, 2 * h, 2 * h + 1) for i in I]

    components = []
    for i, j in permutations(range(h), 2):
        K = {s: Z.extract(rows([i]), rows([j])) for s, Z in M.items()}
        if not any(z for Z in K.values() for z in Z):
            continue
        # The rows of the crossed maps, summed over all second directions.
        Qs = []
        for u in U:
            mats = [(v, K.get(tuple(Matrix(u) * Matrix(v).T), zeros(4))) for v in V]
            A = Matrix(
                8,
                8,
                lambda r, c, u=u, mats=mats: sum(
                    u[c // 4] * v[r // 2 % 2] * Z[2 * (r // 4) + r % 2, c % 4]
                    for v, Z in mats
                ),
            )
            if any(A):
                Qs.append(A)
        qrank = Matrix.vstack(*Qs).rank() if Qs else 0
        components.append([i, j, len(Qs), qrank])
    ranks = []
    for I in power(tuple(range(h))):
        if not I:
            continue
        idx = rows(I)
        ranks.append([I, sum(Z.extract(idx, idx).rank() for Z in M.values())])
    return M, {
        "det": str(d),
        "ranks": count,
        "arrows": components,
        "projections": ranks,
    }


def charge(M, N):
    assert set(M) == set(N)
    return sum(sum(int(v != 0) for v in M[s] - N[s]) for s in M)


def replay(n, E):
    api = {}
    for F in power(E):
        M, t = links(n, F)
        assert M is not None
        assert t["arrows"] == sorted([i, j, 4, 6] for i, j, z in F)
        assert all(r == 7 * len(I) for I, r in t["projections"])
        api[F] = M
    bills = []
    for order in permutations(range(len(E))):
        F = E
        row = []
        for i in order:
            K = tuple(t for t in F if t != E[i])
            row.append(charge(api[F], api[K]))
            F = K
        bills.append([sum(row), order, row])
    return {
        "links": [[i, j, str(t)] for i, j, t in E],
        "data": links(n, E)[1],
        "bills": sorted(bills),
        "direct": charge(api[E], api[()]),
    }


def run(times, inputs):
    result = []
    D = Matrix([[1, 1], [0, 1]])
    for t in (Q(1, 3), Q(1, 2)):
        p = [t, 1 - t]
        q = [1 / (1 - t), -t / (1 - t)]
        assert (Matrix(p).T * D * Matrix(q))[0] == 0
        A = tuple((0, j + 1, x) for j, x in enumerate(p))
        C = tuple((j + 1, 0, x) for j, x in enumerate(q))
        F = tuple(
            (i, j + 2, p[i] * q[j]) for i, j in product(range(2), repeat=2) if D[i, j]
        )
        _, both = links(3, A + C)
        result.append(
            {
                "price": str(t),
                "out": replay(3, A),
                "back": replay(3, C),
                "both": both,
                "grid": replay(4, F),
            }
        )
    B = [rational([(0, 1), (1, 2)]), rational([(0, 1), (1, 2), (2, 0)])]
    return {
        "stations": result,
        "controls": [[t["graph"], t["compressions"]] for t in B],
    }
