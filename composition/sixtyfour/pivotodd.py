"""Parity of measurements after saturation of the actual Walsh addresses."""

from itertools import product

from ..sixtythree.pivotmeet import np, past, sign_tables, walsh
from ._write import emit


def inputs():
    T = sign_tables()
    H = walsh(256)

    def marks(s, i, j):
        return [16 * a + b for a, b in product(T[s][i], T[s][j])]

    mixed = past(61, "pivotmixed")["masks"]
    for n, rows, cols, _wins in past(63, "pivotpaired")["mixed"]:
        R, S = mixed[n]["groups"]
        C = np.array([np.asarray(v) @ H[marks(0, i, j)] for i, j, v in R])
        I = cols[0][0][:4]
        avail = sorted(set(range(256)) - {k for i, j, v in S for k in marks(1, i, j)})
        w = next(a for i, j, a in S if marks(1, i, j) == I)
        y = C[:, I] @ w
        assert (abs(y) == 16).all() and (abs(C) == 4).all()
        yield n, H, rows, cols, C // 4, I, y // 16, avail


def parity(rows):
    # Primitive at two on the available columns including the target.
    pivots = {}
    for v in rows:
        a = v.astype(object)
        for _ in range(120):
            if not np.any(a):
                break
            q = np.flatnonzero(a % 2)
            if not len(q):
                a //= 2
                continue
            j = int(q[0])
            if j not in pivots:
                pivots[j] = a
                break
            a = a - pivots[j]
        else:
            raise ValueError("unresolved rank")
    return [
        int(z)
        for z in np.array(list(pivots.values())).T % 2 @ (1 << np.arange(len(pivots)))
    ]


def price(C, I, y, avail):
    v = parity(np.column_stack([C[:, I + avail], y]))
    basis = {0}
    for x in v[:4]:
        basis |= {f ^ x for f in basis}

    def red(t):
        return min(t ^ x for x in basis)

    tags = [red(x) for x in v[4:-1]]
    need = red(v[-1])
    pool = set(tags)
    single = pool | {0}
    twice = {a ^ b for a in single for b in single}
    if need == 0:
        dist = 0
    elif need in single:
        dist = 1
    elif need in twice:
        dist = 2
    elif any(need ^ v in twice for v in single):
        dist = 3
    else:
        piv = {}

        def reduce(z):
            while z and z.bit_length() in piv:
                z ^= piv[z.bit_length()]
            return z

        for z in sorted(pool):
            u = reduce(z)
            if u:
                piv[u.bit_length()] = u
        assert reduce(need)
        dist = None
    return [len(pool), dist, need, tags]


def run():
    output = []
    for n, H, rows, cols, C, I, y, avail in inputs():
        V = price(C, I, y, avail)
        costs = []
        for J, a, b in rows:
            if sum(v != "0" for v in a) > 1:
                a, b = b, a
            budget = np.array(list(map(int, b))) @ H[J]
            goal = np.array(list(map(int, a))) @ H[J]
            w = np.array([1, -1, 1, 1])
            z = goal[I] @ w
            assert z % 2 == 0
            test = price(np.vstack([C, budget]), I, np.r_[y, z // 2], avail)
            costs.append(test)
        output.append([n, V, costs])
        print(n, V[:2], [s[:2] for s in costs], flush=True)
    return output


if __name__ == "__main__":
    emit(run)
