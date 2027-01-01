"""Ordered degree with an unreliable port and genuinely transported products."""

from itertools import combinations, product

from ..sixtyfour.pivotports import L, np
from ._write import emit


def geometry():
    E = np.eye(8, dtype=complex)
    one, a, b, w, p, *_ = E
    u, v = a + 1j * b, a - 1j * b

    def left(x):
        return np.einsum("i,ijk->jk", x, L)

    U = left(u)

    def wedge(x, y):
        return np.outer(x, y) - np.outer(y, x)

    C = [-1, 0, 1, 1j]
    docs = []
    for h in [u + U @ p, U @ p, w + 1j * p, p - 1j * E[5]]:
        X = [h + c * U @ h for c in C]
        assert all(x @ x == 0 and u @ x == 0 for x in X)
        operators = []
        for c, x in zip(C, X):
            t = -1j * c
            F = E + 2 * t * wedge(w, u) - 2 * t**2 * np.outer(u, u)
            B = F @ left(F.T @ x) @ F.T
            assert np.array_equal(B, left(h) @ (E - c * U))
            operators.append(B)
        tests = []
        for t in range(4):
            addr = one + t * v
            ans = [B @ addr for B in operators]
            visible = bool(np.any(left(h) @ U @ addr))
            assert all(
                bool(np.any(wedge(x, y))) == visible for x, y in combinations(ans, 2)
            )
            if not visible:
                assert all(np.array_equal(ans[0], x) for x in ans)
            tests.append(visible)
        assert sum(tests) >= 3
        docs.append(tests)
    return docs


def policy(R, word, bad, err):
    tested = []

    def ask(j, k):
        tested.append([j, k])
        return err[j] if k == bad else word[j]

    spent = False
    for j in range(R):
        x = ask(j, 2 if spent else 0)
        if not spent:
            y = ask(j, 1)
            if x != y:
                spent = True
                z = ask(j, 2)
                x = z if z == y else x
        if x:
            return j, x, len(tested)
    raise AssertionError


def run():
    geo = geometry()
    records = []
    for r in range(1, 6):
        n = m = 0
        for mask in range(1, 1 << r):
            start = (mask & -mask).bit_length() - 1
            for value in (1, 2):
                W = [value * (mask >> i & 1) for i in range(r)]
                for b in range(3):
                    for row in product(range(3), repeat=r):
                        i, t, L = policy(r, W, b, row)
                        assert (i, t) == (start, value)
                        n += 1
                        m = max(m, L)
        assert m == 2 * r + 1
        records.append([r, n, m])
    return {"geometry": geo, "coefficient": records}


if __name__ == "__main__":
    emit(run)
