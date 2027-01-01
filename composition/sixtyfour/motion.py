"""Independent contacts and the two marked period germs over F_457."""

from itertools import product
from random import Random

import numpy as np

from ._write import emit

P = 457
E = [(6 - i - j, i, j) for i in range(7) for j in range(7 - i)]
D = [[1, 1, 1], [1, 1, pow(-4, -1, P)]]


def pivots(m):
    a = m.copy() % P
    r = 0
    for i, c in enumerate(a.T):
        t = np.flatnonzero(c[r:])
        if not len(t):
            continue
        j = t[0] + r
        a[[j, r]] = a[[r, j]]
        a[r] = a[r] * pow(int(a[r, i]), -1, P) % P
        v = c.copy()
        v[r] = 0
        a[:] = (a - v[:, None] * a[r]) % P
        r += 1
        yield i


def inverse(m):
    a = np.concatenate((m, np.eye(len(m), dtype=int)), axis=1)
    for i in range(len(m)):
        j = i + np.flatnonzero(a[i:, i] % P)[0]
        a[[j, i]] = a[[i, j]]
        a[i] = a[i] * pow(int(a[i, i]), -1, P) % P
        v = a[:, i].copy()
        v[i] = 0
        a[:] = (a - v[:, None] * a[i]) % P
    return a[:, len(m) :]


def contacts():
    return np.array(
        [
            [x, y, pow(x, 5, P), pow(y, 5, P)]
            for x, y in product(range(P), repeat=2)
            if (1 + x**6 + y**6) % P == 0
            and pow(x, 24, P) == 1
            and (y == 0 or pow(y, 24, P) == P - 4)
        ]
    )


def evals(z):
    def side(x, y):
        xp = np.array([[pow(int(a), i, P) for a in x] for i in range(7)])
        yp = np.array([[pow(int(a), i, P) for a in y] for i in range(7)])
        return np.array([xp[i] * yp[j] % P for _, i, j in E]).T

    return np.hstack((side(*z[:, :2].T), side(*z[:, 2:].T)))


def jet(z, c):
    # Polynomial equations F,G, two tangency determinants, incidence.
    n = len(z)

    def mul(a, b):
        return np.stack([(a[: i + 1] * b[i::-1]).sum(0) % P for i in range(n)])

    def side(w, q, h):
        def powers(x):
            r = [np.zeros_like(x), x]
            r[0][0] = 1
            for _ in range(5):
                r.append(mul(r[-1], x))
            return np.array(r)

        x, y = map(powers, w.transpose(2, 0, 1))
        i, j = np.array(E).T[1:, :, None]

        def linear(a, b, weights):
            m = mul(x[a.ravel()].transpose(1, 0, 2), y[b.ravel()].transpose(1, 0, 2))
            return (mul(m, h[:, :, None]) * weights).sum(1) % P

        return linear(i, j, 1), (
            mul(linear(i - 1, j, i), q[:, :, 1]) - mul(linear(i, j - 1, j), q[:, :, 0])
        ) % P

    f, t = side(z[:, :, :2], z[:, :, 2:], c[:, :28])
    g, u = side(z[:, :, 2:], z[:, :, :2], c[:, 28:])
    l = mul(z[:, :, :2], z[:, :, 2:]).sum(-1)
    l[0] += 1
    return np.stack((f, g, t, u, l), axis=-1) % P


def arc(k, seed, order):
    z = contacts()
    assert len(z) == 78
    rng = Random(seed)
    perm = rng.sample(range(78), 78)
    j = evals(z)
    nodes = [perm[i] for i in pivots(j[perm].T)][:k]
    cols = list(pivots(j[nodes]))
    assert len(cols) == k
    free = sorted(set(range(56)) - set(cols))
    c = np.zeros((order + 1, 56), dtype=int)
    for s, row in enumerate(D):
        for i, v in enumerate(row):
            c[0, 28 * s + E.index(tuple(6 * int(i == b) for b in range(3)))] = v
    w = np.zeros((order + 1, k, 4), dtype=int)
    w[0] = z[nodes]
    assert not jet(w[:1], c[:1]).any()

    def unit(t):
        t[1] = 1
        a = jet(w[:2], c[:2])[1]
        t[1] = 0
        return a

    A = np.stack([unit(w[:, :, i]) for i in range(4)], axis=2)
    B = np.stack([unit(c[:, i]) for i in cols], axis=2)
    assert np.array_equal((B[:, 0] + B[:, 1] - 6 * B[:, 4]) % P, j[nodes][:, cols])
    assert not ((A[:, 0] + A[:, 1] - 6 * A[:, 4]) % P).any()
    U = inverse(j[nodes][:, cols])
    V = np.stack([inverse(m[:4]) for m in A])
    c[1, free] = [rng.randrange(P) for _ in free]
    for i in range(1, order + 1):
        err = jet(w[: i + 1], c[: i + 1])[-1]
        h = -U @ (err[:, 0] + err[:, 1] - 6 * err[:, 4]) % P
        c[i, cols] = h
        w[i] = (-V @ (err[:, :4] + B[:, :4] @ h)[:, :, None])[:, :, 0] % P
    assert not jet(w, c).any()
    return nodes, c, int(np.count_nonzero(j @ c[1] % P))


def periods(c, diag):
    # All reduced classes of degree 0,6,12. Intermediate numerators through 18.
    exps = [
        (d - i - j, i, j)
        for d in range(0, 19, 6)
        for i in range(d + 1)
        for j in range(d + 1 - i)
    ]
    normal = [e for e in exps if max(e) < 5]
    assert len(normal) == 21
    ix = {e: i for i, e in enumerate(exps)}
    good = [ix[e] for e in normal]
    bad = [i for i in range(len(ix)) if i not in good]

    def up(e, f):
        return tuple(a + b for a, b in zip(e, f, strict=True))

    shift = np.array([[ix[up(e, f)] for f in E] for e in normal])
    law = []
    for r in bad:
        e = exps[r]
        i = next(i for i, t in enumerate(e) if t >= 5)
        v = pow(6 * diag[i], -1, P)
        l = list(e)
        l[i] -= 6
        k = sum(e) // 6
        law.append(
            (
                r,
                ix.get(tuple(l), 0),
                (e[i] - 5) * v * 2 * pow(2 * k - 1, -1, P) % P,
                [ix[up(l, a)] if a[i] else 0 for a in E],
                [-a[i] * v % P for a in E],
            )
        )
    r, b, f, H, Q = map(np.array, zip(*law, strict=True))
    R = np.zeros((len(c), len(exps), 21), dtype=np.int64)
    R[0, good] = np.eye(21, dtype=int)
    for n in range(len(c)):
        if n:
            dc = np.arange(1, n + 1)[:, None] * c[1 : n + 1] % P
            T = (dc[:, :, None, None] * R[n - 1 :: -1, shift.T]).sum((0, 1)) % P
            R[n, good] = (
                T
                * np.array(
                    [-(sum(e) // 3 + 1) * pow(2 * n, -1, P) % P for e in normal]
                )[:, None]
                % P
            )
        if n == len(c) - 1:
            break
        if n:
            U = (c[1 : n + 1, :, None, None] * R[n - 1 :: -1, H.T]).sum(0) % P
            R[n, r] = (Q[:, :, None] * U.transpose(1, 0, 2)).sum(1) % P
        for d in (6, 12, 18):
            l = np.array([sum(exps[i]) == d for i in r])
            R[n, r[l]] = (R[n, r[l]] + f[l, None] * R[n, b[l]]) % P
    return R[:, 0, :]


def trial(k, seed, order=21):
    nodes, c, moved = arc(k, seed, order)
    a, b = [periods(v, d) for v, d in zip(np.hsplit(c, 2), D, strict=True)]

    def invariant(x):
        assert len(list(pivots(x[:21]))) == 21 and x[2, -1]
        top = int(x[21] @ inverse(x[:21])[:, -1]) % P
        ratio = int(x[3, -1]) * pow(int(x[2, -1]), -1, P) % P
        return [top, ratio, (top - ratio) % P]

    ia, ib = map(invariant, (a, b))
    return {
        "projective": [ia, ib],
        "nodes": nodes,
        "seed": seed,
        "order": order,
        "first_order_smoothed": moved,
        "left": list(pivots(a.T)),
        "right": list(pivots(b.T)),
        "joint": list(pivots(np.hstack((a, b)).T)),
        "tangent": c[1].tolist(),
    }


def run():
    return {str(k): trial(k, 1) for k in (41, 45)}


if __name__ == "__main__":
    emit(run)
