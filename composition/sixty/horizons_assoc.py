"""Polarized rank-four translations, ordered products and the physical sign stock."""

from itertools import combinations, combinations_with_replacement, product

import numpy as np

from ..fiftyseven.horizons_geometry import octonion
from .horizons_lags import damage, setup
from .horizons_sensors import populations


def table():
    def cross(z):
        return int(z & 6 == 6) + 2 * int(z & 5 == 5) + 4 * int(z & 3 == 3)

    L = np.zeros((8, 8, 8), int)
    R = L.copy()
    for r, u, v in product(range(8), repeat=3):
        s, x = octonion(r, u)
        t, y = octonion(u, v)
        h, z = octonion(x, v)
        l, q = octonion(r, y)
        assert z == q == r ^ u ^ v
        L[r, u, v], R[r, u, v] = s * h, t * l
        assert (
            int(s * h != t * l)
            == (r & (cross(u) ^ cross(v) ^ cross(u ^ v))).bit_count() % 2
        )
    return L, R


def cost(H, pairs, labels):
    a, b = np.array(pairs).T
    hit = H[:, None, a] == H[None, :, b]
    mask = [
        [int.from_bytes(t, "little") for t in line]
        for line in np.packbits(hit, axis=2, bitorder="little")
    ]
    n = len(mask)
    assert all(mask[i][i] for i in range(n))
    singles = [
        next(k for k in range(len(pairs)) if mask[i][i] >> k & 1) for i in range(n)
    ]
    pairsok = [
        (i, j) for i, j in combinations(range(n), 2) if not mask[i][i] & mask[j][j]
    ]
    d = next(
        (
            x
            for x in combinations(range(n), 3)
            if all(not mask[i][i] & mask[j][j] for i, j in combinations(x, 2))
        ),
        None,
    )
    assert d

    def allowed(k):
        V = list(range(k))
        P = []
        for i, j in [(0, 0), *combinations(V, 2)]:
            v = V.copy()
            v[i], v[j] = v[j], v[i]
            P.append(v)
        return sorted({tuple(v[t] for t in s) for s, v in product(P, repeat=2)})

    small = allowed(3)
    full = allowed(4)

    def failed(x, perms):
        for p in perms:
            M = [mask[u][x[p[i]]] for i, u in enumerate(x)]
            m = (1 << len(pairs)) - 1
            q = 0
            for v in M:
                q = (q & v) | m
                m &= v
            if q:
                return p, (q & -q).bit_length() - 1
        return None

    good = {(i, j) for i, j in pairsok if not mask[i][j] & mask[j][i]}
    triangles = [
        x
        for x in combinations(range(n), 3)
        if all(t in good for t in combinations(x, 2))
    ]
    late = [x for x in triangles if not failed(x, small)]
    if not late:
        # Enumerating until one success suffices once the lower bound is four.
        L = sorted(range(n), key=lambda i: (mask[i][i].bit_count(), i))
        for x in combinations_with_replacement(L, 4):
            if not failed(x, full):
                late = [x]
                break
    assert late

    def show(seq):
        return [labels[j] for j in seq]

    return {
        "missed": singles,
        "pairs": len(pairsok),
        "pair": show(pairsok[0]),
        "timely": show(d),
        "counter": failed(d, small),
        "triangles": len(triangles),
        "late": show(late[0]),
    }


def run():
    _, T, _groups, pairs, labels, _P, D, _ = setup(True, populations())
    V = np.array(
        [[((w >> i) ^ (w >> ((i + 1) % 14))) & 1 for i in range(14)] for w in T], int
    )
    Z = V + 2 * np.roll(V, -1, axis=1) + 4 * np.roll(V, -2, axis=1)
    left, right = table()
    a, b = np.array(pairs).T
    flip = np.array([i // 4 + i % 4 // 2 * 2 + i % 2 * 4 for i in range(8)])
    sets = {}
    families = []
    equality = left != right
    for name, A in [("polar", equality), ("left", left), ("right", right)]:
        L = list(product(range(1, 8), range(1, 8 if name == "polar" else 14)))

        def obs(U, A=A, L=L):
            return np.array([A[r, U, np.roll(U, -k, axis=1)].sum(1) for r, k in L])

        H = obs(Z)
        M = obs(flip[Z])
        reverse = obs(Z[:, ::-1])
        if name == "polar":
            assert np.array_equal(H, reverse)
            assert all(
                np.array_equal(M[i], H[L.index((flip[r], k))])
                for i, (r, k) in enumerate(L)
            )
        B = H[:, a] != H[:, b]
        counts = [
            int(B[[i for i, (r, k) in enumerate(L) if r == x]].any(0).sum())
            for x in range(1, 8)
        ]
        unresolved = [j for j in range(len(pairs)) if not B[:, j].any()]
        crossed = [j for j in range(len(pairs)) if (M[:, a[j]] == H[:, b[j]]).all()]
        record = {
            "visible": counts,
            "unresolved": unresolved,
            "reversed": crossed,
            "best": int(B.sum(1).max()),
        }
        if name == "polar":
            record["packet"] = [
                [label, int((D[k, unresolved] > 0).sum())]
                for k, label in enumerate(labels)
            ]
        else:
            record["prices"] = cost(H, pairs, L)
            families.extend((H, M))
        sets[name] = record
    return {
        "polar_events": int(equality.sum()),
        "words": [[T[i], T[j]] for i, j in pairs],
        "readings": sets,
        "hidden": common(families, pairs),
    }


def common(families, pairs):
    n = len(families[0].T)
    H = np.hstack(families)
    cross = [
        (i + n * r, j + n * s) for i, j in pairs for r, s in product(range(4), repeat=2)
    ]
    a, b = np.array(cross).T
    X = H[:, a]
    Y = H[:, b]
    miss = [
        int.from_bytes(v, "little")
        for v in np.packbits(X == Y, axis=1, bitorder="little")
    ]
    assert all(x & y for x, y in combinations(miss, 2))
    clean = [
        (i, j, k)
        for i, j, k in combinations(range(len(miss)), 3)
        if not miss[i] & miss[j] & miss[k]
    ]
    ok = set(clean)
    installed = [
        (i, j, k, t)
        for i, j, k in clean
        for t in range(k + 1, len(miss))
        if (i, j, t) in ok and (i, k, t) in ok and (j, k, t) in ok
    ]
    # If two of four attempts repeat, deleting a different one leaves at
    # most two distinct features, already excluded in the clean case.
    D = X != Y

    def failure(seq):
        distances = D[list(seq)].sum(0)
        # Prioritize the weakest undisturbed pair for repetition scans.
        if len(seq) > 4 and distances.min() <= 1:
            return int(distances.argmin())
        for j in np.flatnonzero(distances <= 5):
            obs = tuple((int(X[k, j]), int(Y[k, j])) for k in seq if D[k, j])
            if damage(obs) is not None:
                return int(j)
        return None

    hits = []
    for T in installed:
        initial = failure(T)
        assert initial is not None
        for size in range(5, 13):
            best = next(
                (
                    v
                    for v in combinations_with_replacement(T, size)
                    if failure(v) is None
                ),
                None,
            )
            if best:
                break
        assert best
        hits.append([T, initial, best])
    return {
        "minimum_distance": int(D.sum(0).min()),
        "clean": len(clean),
        "example": clean[0],
        "installed": hits,
    }
