"""LXI. Graph choices and their differences on the second K3 pencil."""

from itertools import combinations, permutations, product

import numpy as np

from ..lvii_pilot.gln.k3graph import Jet, ell, forward, invariants, inverse, jac, points
from .observations import emit
from .strata_octic import det


def rank(a, p):
    m = np.asarray(a).copy() % p
    i = 0
    for j in range(m.shape[1]):
        k = next((k for k in range(i, len(m)) if m[k, j]), None)
        if k is None:
            continue
        m[[i, k]] = m[[k, i]]
        rows = m[:, j] * pow(int(m[i, j]), -1, p)
        rows[i] = 0
        m = (m - rows[:, None] * m[i]) % p
        i += 1
    return i


def readings(a):
    table = {}
    for k in range(7):
        good = []
        for j in combinations(range(6), k):
            if len({tuple(row) for row in a[:, j]}) == 6:
                good.append(j)
        if good:
            table[k] = [len(good), good[0]]
    return table


def sections():
    r = list(product(range(3), range(3)))
    q = [(i, j) for i, j in r if j]
    vec = np.array([[1, 0], [0, 1], [-1, -1]])
    raw = np.array([np.kron(vec[i], vec[j]) for i, j in r])
    g = np.array([[2, -1], [-1, 2]])
    dot = 2 * raw @ np.kron(g, g) @ raw.T
    metric = np.array(
        [
            [0 if (i, j) == (s, t) else 12 - 4 * (i != s) - 4 * (j != t) for s, t in r]
            for i, j in r
        ]
    )
    assert np.array_equal(2 * (dot[0, 0] - dot), 3 * metric)
    order = [r.index(a) for a in q]
    h = metric[order][:, order]
    v = raw[order]
    tests = []
    for sub in combinations(range(6), 5):
        a, b, c, d, e = sub
        w = v[[b, c, d, e]] - v[a]
        gram = 2 * w @ np.kron(g, g) @ w.T
        assert det(gram) * 9 == 16 * 9**4
        tests.append([sub, det(w), rank(w, 3), det(gram)])
    # Full Mordell-Weil lattice expressed using the first five sections.
    w = v[1:5] - v[0]
    un = np.rint(3 * np.linalg.inv(w)).astype(np.int64)
    assert np.array_equal(un @ w, 3 * np.eye(4, dtype=np.int64))
    lifts = (v - v[0]) @ un
    assert not np.any(lifts % 3)
    y = lifts // 3
    actions = []
    for f in permutations(range(3)):
        d = sum(i > j for i, j in combinations(f, 2)) % 2
        im = [q.index((f[i], 3 - j if d else j)) for i, j in q]
        rot = y[im[1:5]] - y[im[0]]
        old = v[im[1:5]] - v[im[0]]
        naive = un @ old // 3
        assert np.array_equal(w @ naive, rot @ w)
        one = np.eye(4, dtype=np.int64)
        n = 1 if f == (0, 1, 2) else 2 if d else 3
        assert np.array_equal(np.linalg.matrix_power(rot, n), one)
        actions.append(
            [
                f,
                im,
                int(rot.trace()),
                rank(rot - one, 3),
                rank(naive - one, 3),
                rot.tolist(),
            ]
        )
    quot = np.array([[i == j for j in range(6)] for i in range(6)], dtype=np.int64)

    # Minimum mismatches of an entire panel after any one erased reading.
    def surviving(m):
        return min(np.sum(m[a] != m[b]) for a, b in combinations(range(6), 2))

    return {
        "gram9": dot.tolist(),
        "distances3": h.tolist(),
        "subsets": tests,
        "readings": readings(h),
        "equality": readings(quot),
        "panel_distances": [int(surviving(h)), int(surviving(quot))],
        "affine_dimension": [rank(v - v[0], 3), rank(y, 3)],
        "actions": actions,
    }


def sample():
    p = 61
    a = Jet(p, 2)
    d = a * a - 1
    c = 2 * (a * a + 1) / d
    delta = Jet(p, 27)
    roots = [Jet(p, i) for i in range(1, p) if Jet(p, i) ** 3 - 3 * i + c == 0]
    assert len(roots) == 3
    xs, ys = points(p, a)
    data = []
    for (x, y), (r, s) in product(xs, ys):
        try:
            S, V, X, H = ell(a, delta, (x, y, r, s))
            if not (V.v and H.v):
                continue
            cot = jac(S, X) * pow(V.v * H.v, -1, p) % p
            coord = invariants(x, y, r, s)
            row = []
            for root, e in product(roots, [delta, -delta]):
                t, u, b = forward(a, e, root, coord)
                assert inverse(a, e, root, (t, u, b)) == coord
                assert jac(t, u) == 3 * b.v * cot % p
                U = d * b / (t * t - 4 * a * a) ** 2
                if not U.v or not b.v:
                    raise ZeroDivisionError
                row.append([root.v, e.v, t.v, u.v, b.v, U.v])
            assert len({tuple(t[2:5]) for t in row}) == 6
            assert len({z[-1] for z in row}) == 2
            data.append([[x.v, y.v, r.v, s.v], cot, row])
            if len(data) == 4:
                break
        except ZeroDivisionError:
            continue
    assert len(data) == 4
    return data


def counts(n):
    # F25 = F5[x]/(x^2-2). Represent aa + x*bb by aa + 5 bb.
    def add(a, b):
        return (a + b) % 5 + 5 * ((a // 5 + b // 5) % 5)

    def mul(a, b):
        return (a % 5 * b % 5 + 2 * (a // 5) * (b // 5)) % 5 + 5 * (
            (a // 5 * (b % 5) + b // 5 * (a % 5)) % 5
        )

    sq = [mul(t, t) for t in range(n)]
    cube = [mul(t, sq[t]) for t in range(n)]

    def number(rhs):
        return 1 + sum(sq.count(v) for v in rhs)

    E1 = [add(add(cube[x], mul(4, sq[x])), add(mul(2, x), 4)) for x in range(n)]
    E2 = [add(1, mul(4, cube[x])) for x in range(n)]
    a, b = [n + 1 - number(x) for x in (E1, E2)]
    nodes = (1 + E1.count(0)) * (1 + E2.count(0))
    K = (n + 1) ** 2 + a * b + n * nodes
    summands = []
    # At a=2 both coefficients are -1 mod 5 and e=t.
    for t in range(n):
        d = add(sq[t], 4)
        w = mul(4, mul(cube[d], sq[t]))
        N = number([add(i, w) for i in cube])
        f = 0
        if d == 0:
            f = 1 + cube.count(1)
        if t == 0:
            f = 2
        summands.append(N + n * f)
    summands.append(1 + 7 * n)
    y = sum(summands)
    assert y == (n + 1) ** 2 + a * b + n * (2 * (1 + cube.count(1)) + 8)
    return [
        n,
        a,
        b,
        nodes,
        summands,
        y,
        K,
        [(y - 1 - n * n - a * b) // n, (K - 1 - n * n - a * b) // n],
    ]


def rotations():
    data = []
    for graph in ["Y", "K"]:
        # U(6) or U, A2,E6 and 2 copies of invariant D4.
        if graph == "Y":
            tr = np.eye(18, dtype=np.int64)
            for i in [0, 3]:
                tr[i : i + 3, i : i + 3] = np.roll(np.eye(3, dtype=np.int64), 1, axis=0)
            discr = 3 * 3 * 3**2
        else:
            tr = np.eye(18, dtype=np.int64)
            for i in [0, 3, 6, 9]:
                tr[i : i + 3, i : i + 3] = np.roll(np.eye(3, dtype=np.int64), 1, axis=0)
            discr = 36 * 2**4 * 6**4
        norm = np.eye(18, dtype=np.int64) + tr + tr @ tr
        r = int(norm.trace() // 3)
        v = 0
        while discr % 3 == 0:
            v += 1
            discr //= 3
        data.append([graph, r, rank(norm, 3), v, r - v])
    return data


def run():
    return {
        "pencils": sections(),
        "graphs": sample(),
        "counts": [counts(n) for n in (5, 25)],
        "norms": rotations(),
    }


if __name__ == "__main__":
    emit(run)
