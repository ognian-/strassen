"""Walk normal cones of the two-loss polytope using exact pivot tests."""

from gmpy2 import lcm
from gmpy2 import mpq as Q
from gmpy2 import mpz as Z

from ..fiftythree._lottery import frac
from ._window import fixed, grouped
from .common import old

N = 17
ONES = [1] * 15 + [0, 0]
ZERO = [0] * N


def price_row(row):
    b = Z(1)
    for x in row:
        b = lcm(b, x.denominator)
    return [b // x.denominator * x.numerator for x in row], b


def scaled(v):
    a, b = price_row(v)
    return a, b


def pack(v):
    a, b = scaled(v)
    return [[str(i) for i in a], str(b)]


class Table:
    def __init__(self, B, G):
        self.byid = {}
        self.id = []
        self.rows = []
        self.scale = []
        distinct = set()
        for kind, Y in enumerate((G, B)):
            for addr, row in Y:
                a, b = price_row(row)
                z = a + ([-b, 0] if not kind else [0, -b])
                k = tuple(z)
                if k not in distinct:
                    distinct.add(k)
                    self.put((kind, *addr), z, b)
        for j in range(15):
            r = ZERO.copy()
            r[j] = -1
            self.put((2, j), r, 1)

    def put(self, k, a, b):
        self.byid[k] = len(self.id)
        self.id.append(k)
        self.rows.append(a)
        self.scale.append(b)


def training(T):
    L = old("lottery")["certificates"][-1]
    names = [(0, *k) for k in L[3]] + [(1, *L[-1][0][1])]
    names += [(2, j) for j in range(15) if j not in L[2]]
    return [T.byid[i] for i in names]


def retro(T):
    # Only for a starting vertex. All feasibility and optimality tests
    # below use the original rational rows.
    import numpy as np
    from scipy.optimize import linprog

    H = np.array([[float(a / b) for a in r] for r, b in zip(T.rows, T.scale)])
    result = linprog(
        [0] * 15 + [1, 1e-6],
        A_ub=H,
        b_ub=np.zeros(len(H)),
        A_eq=[ONES],
        b_eq=[1],
        bounds=(None, None),
        method="highs-ds",
        options={
            "primal_feasibility_tolerance": 1e-9,
            "dual_feasibility_tolerance": 1e-9,
        },
    )
    assert result.success
    S = np.flatnonzero(result.ineqlin.residual < 1e-9).tolist()
    assert len(S) == 16, (len(S), [T.id[i] for i in S])
    return S


def inverse(T, S):
    assert len(S) == 16
    A = [
        list(map(Q, r)) + [Q(i == j) for j in range(N)]
        for i, r in enumerate([T.rows[p] for p in S] + [ONES])
    ]
    for k in range(N):
        i = next(i for i in range(k, N) if A[i][k])
        A[k], A[i] = A[i], A[k]
        B = [x / A[k][k] for x in A[k]]
        for j, r in enumerate(A):
            if k != j and r[k]:
                b = r[k]
                A[j] = [x - b * y for x, y in zip(r, B)]
        A[k] = B
    return [r[N:] for r in A]


def dot(r, x):
    return sum(a * b for a, b in zip(r, x) if a and b)


def ratio(T, S, x, d):
    v, _ = scaled(x)
    w, _ = scaled(d) if d is not None else (None, None)
    best = None
    tight = []
    ties = []
    for j, r in enumerate(T.rows):
        slack = -dot(r, v)
        assert slack >= 0, (T.id[j], float(slack))
        if not slack:
            tight.append(j)
            if j in S:
                continue
        if w is None:
            continue
        a = dot(r, w)
        if a <= 0:
            continue
        if best is None or slack * best[1] < a * best[0]:
            best = (slack, a)
            ties = [j]
        elif slack * best[1] == a * best[0]:
            ties.append(j)
    assert set(S) <= set(tight)
    if w is None:
        return None
    assert ties
    return ties[0]


def data(T, S):
    A = inverse(T, S)
    x = [r[-1] for r in A]
    assert sum(x[:15]) == 1 and min(x) >= 0
    # Multipliers for minimizing g + t h. The last row is normalization.
    f = [-a for a in A[-2]]
    v = [-a for a in A[-1]]
    assert x[-2] == -f[-1] and x[-1] == -v[-1]
    return A, x, f, v


def dual(T, S, a):
    U = [a[j] * T.scale[i] for j, i in enumerate(S)]
    assert min(U) >= 0
    assert sum(u for i, u in zip(S, U) if T.id[i][0] == 0) == 1
    return U


def proof(T, S, x, f, v, t):
    y = [q + p * t for q, p in zip(f, v)]
    U = dual(T, S, y)
    assert sum(z for j, z in zip(S, U) if T.id[j][0] == 1) == t
    assert -y[-1] == x[-2] + t * x[-1]
    return {
        "rows": [T.id[i] for i in S],
        "weights": pack(x),
        "dual": pack(U),
        "slope": frac(t),
        "value": frac(-y[-1]),
        "rates": [float(x[-2]), float(x[-1])],
    }


def walk(T, S, primary):
    basis = []
    starts = []
    intervals = []
    anchors = {}
    t = Q(0)
    cap = Q(4, 5)
    X = None
    bridge = None
    walked = set()
    while True:
        k = tuple(sorted(S))
        assert k not in walked
        walked.add(k)
        A, x, f, v = data(T, S)
        assert all(q + t * p >= 0 for q, p in zip(f[:-1], v[:-1]))
        if X is None:
            anchors["grouped"] = proof(T, S, x, f, v, t)
            if primary:
                _, K, W = fixed()[1]
                assert [x[i] for i in K] == W and len(K) == sum(bool(z) for z in x[:15])
        else:
            assert (
                X[-1] >= x[-1]
                and X[-2] <= x[-2]
                and X[-2] + t * X[-1] == x[-2] + t * x[-1]
            )
            if X[-1] > cap >= x[-1]:
                a = (cap - x[-1]) / (X[-1] - x[-1])
                z = [a * p + (1 - a) * q for p, q in zip(X, x)]
                anchors["constrained"] = proof(T, S, z, f, v, t)
                bridge = [len(basis) - 1, len(basis), frac(a)]
        roots = [(-q / p, i) for i, (q, p) in enumerate(zip(f[:-1], v[:-1])) if p < 0]
        # Break ties by the least global constraint index in both ratio tests.
        u, j = min(roots, key=lambda a: (a[0], S[a[1]])) if roots else (None, None)
        assert u is None or u >= t
        basis.append([T.id[i] for i in S])
        starts.append(
            [float(t), float(x[-2]), float(x[-1]), [float(z) for z in x[:15]]]
        )
        d = [-r[j] for r in A] if j is not None else None
        r = ratio(T, S, x, d)
        if d is None:
            # At the last cone the coefficient of t is a pure pointwise dual.
            V = [v[h] * T.scale[i] for h, i in enumerate(S)]
            assert (
                min(V) >= 0
                and sum(w for w, i in zip(V, S) if T.id[i][0] == 1) == 1
                and -v[-1] == x[-1]
            )
            anchors["individual"] = {
                "rows": basis[-1],
                "weights": pack(x),
                "dual": pack(V),
                "value": frac(-v[-1]),
                "rates": starts[-1][1:3],
            }
            break
        intervals.append([j, T.id[r], float(u)])
        S = S[:]
        S[j] = r
        X = x
        t = u
    return {
        "pivots": intervals,
        "initial": basis[0],
        "vertices": starts,
        "bridge": bridge,
        "certificates": anchors,
    }


def unpack(pair):
    return [Q(a, Z(pair[1])) for a in map(Z, pair[0])]


def test(R, w):
    p, d = scaled(w)
    best = Q(-1)
    active = []
    for a, r in R:
        U, b = price_row(r)
        q = Q(dot(p, U), b * d)
        if q > best:
            active = [a]
            best = q
        elif q == best:
            active.append(a)
    return [float(best), frac(best), active]


def analyze(inputs, primary):
    B, G = grouped(inputs)
    C = [r for r in B if not primary or r[0][1] < 4336]
    H = [r for r in G if not primary or r[0][1] < 4336]
    T = Table(C, H)
    R = walk(T, training(T) if primary else retro(T), primary)
    tests = []
    for name, q in R["certificates"].items():
        w = unpack(q["weights"])[:15]
        T = []
        for l, h in [(3952, 4336), (4336, 4592), (4592, 5232), (5232, 5744)]:
            T.append([l, [test([r for r in A if l <= r[0][1] < h], w) for A in [G, B]]])
        tests.append([name, T])
    R["windows"] = tests
    return R
