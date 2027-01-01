"""Physical ranks, all simultaneous shortages and the two smaller calibrations."""

from fractions import Fraction as Q
from itertools import product
from math import lcm

from ..sixtyfour.pivotloss import contact
from ..sixtyfour.pivotodd import inputs, np, past, sign_tables
from ._write import emit


def rank(A):
    B = np.asarray(A, dtype=np.int64) % 101
    r = 0
    for j in range(B.shape[1]):
        k = next((i for i in range(r, len(B)) if B[i, j]), None)
        if k is None:
            continue
        B[[r, k]] = B[[k, r]]
        B[r] = B[r] * pow(int(B[r, j]), -1, 101) % 101
        for i in range(r + 1, len(B)):
            B[i] = (B[i] - B[i, j] * B[r]) % 101
        r += 1
    return r


def menu(P, T):
    acts = [
        [
            {i for l, line in enumerate(side) if k != l for i, v in line}
            for k in range(3)
        ]
        for side in [P, T]
    ]
    x, y = acts
    d = {}
    for i, j in product(set.union(*x), set.union(*y)):
        h = [a for a in range(3) if i not in x[a]]
        k = [a for a in range(3) if j not in y[a]]
        assert len(h) == len(k) == 1
        d.setdefault((h[0], k[0]), [i, j])
    assert len(d) == 9
    return sorted([*k, *v] for k, v in d.items())


def rectangles():
    E = [past(64, "pivotloss")["rectangles"][0][3][0][-1], past(64, "pivotextend")[-1]]
    data = []
    for p, D in zip(past(60, "batchdistance")["partial"], E):
        R, S = [[[(i, Q(x)), (j, Q(y))] for i, j, x, y in p[z]] for z in ("P", "Q")]
        A, B = [
            [[[i, Q(x)] for i, x in row] for row in side] for side in [D[:2], D[2:]]
        ]
        assert all(contact(u, v) == 1 for u, v in product(R + A, S + B))
        tests = []
        for i, j in product(range(3), repeat=2):
            P, T = [R[i], *A], [S[j], *B]
            den = lcm(*(x.denominator for line in P + T for _, x in line))
            tests.append([i, j, den, menu(P, T)])
        data.append(tests)
    return data


def run():
    data = past(65, "pivotpack")
    _n, H, rows, _cols, C, I, _y, _ = next(r for r in inputs() if r[0] == 26)
    T = sign_tables()
    U = past(61, "pivotmixed")["masks"][26]["groups"][1]
    A = np.array(
        [H[:, [16 * a + b for a in T[1][i] for b in T[1][j]]] @ w for i, j, w in U]
    )
    F = data["F"]
    G = data["answers"]["3"]
    J = sorted(set(rows[0][0] + rows[1][0]))
    K = sorted(set(I + [j for g in G for j, _ in g]))
    for M, L in [(A, F), (C, G)]:
        obs = [M[:, [i for i, _ in u]] @ [x for i, x in u] for u in L]
        assert np.array_equal(obs[0], obs[1]) and np.array_equal(obs[1], obs[2])
    cross = np.array([[int(contact(u, v)) for v in G] for u in F])
    assert (abs(cross) == 1).all() and (cross == cross[0, 0]).all()
    extra = np.array([np.array([a for i, a in u]) @ H[[i for i, a in u]] for u in F])
    ranks = [
        len(J),
        rank(A[:, J]),
        len(K),
        rank(C[:, K]),
        rank(np.vstack([C, extra])[:, K]),
    ]
    print(ranks, flush=True)
    return {
        "ranks": ranks,
        "row": J,
        "col": K,
        "cross": cross.tolist(),
        "menu": menu(F, G),
        "small": rectangles(),
    }


if __name__ == "__main__":
    emit(run)
