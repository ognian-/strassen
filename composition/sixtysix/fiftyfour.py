"""Verify the contact masks and mixed action at the Fermat pair."""

import numpy as np

from ..sixtyfour.motion import E, P, evals, pivots
from ._write import emit


def rank(a):
    return len(list(pivots(a)))


def points():
    second = {}
    for y in range(P):
        second.setdefault(pow(y, 6, P), []).append(y)
    return np.array(
        [
            [x, y, pow(x, 5, P), pow(y, 5, P)]
            for x in range(1, P)
            if pow(x, 24, P) == 1
            for y in second.get((-1 - pow(x, 6, P)) % P, [])
            if y == 0 or pow(y, 24, P) == P - 4
        ]
    )


def differential(t, u):
    # affine Jacobian of the sextic and z Phi_24(t)
    return (t**5 * (t**8 - t**4 + 1) - u * (8 * t**7 - 4 * t**3)) % P


def data():
    z = points()
    assert z.shape == (78, 4)
    j = evals(z)
    xy = (
        np.einsum(
            "ni,nj->nij",
            np.c_[np.ones(78, int), z[:, :2]],
            np.c_[np.ones(78, int), z[:, 2:]],
        ).reshape(78, 9)
        % P
    )
    T = (xy[:, :, None] * j[:, None, :] % P).reshape(78, -1)
    return z, j, T


def weights(z):
    w = []
    for a, b, c, d in z.tolist():
        u = pow(b, 6, P)
        assert u == pow(d, 6, P) * pow(-4, -1, P) % P
        if b and pow(a, 4, P) == P - 1:
            w.append(0)
            continue
        r = differential(a, u)
        assert r == differential(c, u)
        w.append(pow(r, -1, P))
    return np.array(w)


def run():
    z, j, T = data()
    assert (rank(j), rank(T)) == (46, 76)
    start = weights(z)
    primitive = [i for i, e in enumerate(E) if max(e) <= 4]
    f = j[:, primitive]
    g = j[:, [28 + i for i in primitive]]
    mut = []
    roots = [a for a in range(2, P) if pow(a, 3, P) == 1]
    lam = roots[0]
    for i in range(3):
        p = pow(lam, i, P)
        lookup = {tuple(row): k for k, row in enumerate(z.tolist())}
        index = [
            lookup[(a * p % P, b, c * pow(p, -1, P) % P, d)]
            for a, b, c, d in z.tolist()
        ]
        mut.append(start[index])
    assert rank(np.array(mut)) == 2
    forms = []
    reports = []
    for w in mut:
        mask = w != 0
        assert mask.sum() == 54 and rank(T[mask]) == 53 and not (w @ T % P).any()
        M = f.T @ (g * w[:, None]) % P
        assert rank(M) == 16
        forms.append(M.ravel())
        for X in (f, g):
            assert not (X.T @ (X * w[:, None]) % P).any()
        for i, k in zip(*np.nonzero(M), strict=True):
            a, b = E[primitive[i]], E[primitive[k]]
            assert a[2] == b[2] and (a[1] - b[1]) % 2
        # After fixing scaling and first-plane coordinates, no tangent
        # acting by a nontrivial sign character survives.
        cols = primitive + list(range(29, 56))
        even = [i for i in cols if all(a % 2 == 0 for a in E[i % 28])]
        assert rank(j[mask]) == rank(j[mask][:, cols]) == 43
        assert rank(j[mask][:, even]) == len(even) - 3
        reports.append(
            {
                "omitted": np.flatnonzero(~mask).tolist(),
                "weight": w.tolist(),
                "mixed_entries": [
                    [int(i), int(k), int(M[i, k])]
                    for i, k in zip(*np.nonzero(M), strict=True)
                ],
            }
        )
    assert rank(np.array(forms)) == 2
    from collections import Counter

    labels = Counter()
    for x, y in np.array(mut[:2]).T.tolist():
        labels[y * pow(x, -1, P) % P if x else -1] += 1
    assert sorted(labels.values()) == [2, 2, 2, 24, 24, 24]
    tcol = j[
        :,
        [
            E.index((4, 2, 0)),
            E.index((2, 4, 0)),
            28 + E.index((4, 2, 0)),
            28 + E.index((2, 4, 0)),
        ],
    ].sum(1)
    ccol = j[:, 28 + E.index((0, 0, 6))]
    cut = 4 * tcol + ccol
    assert (
        not (cut[start != 0] % P).any() or not ((4 * tcol - ccol)[start != 0] % P).any()
    )
    sign = 1 if not (cut[start != 0] % P).any() else -1
    deriv = (4 * tcol + sign * ccol) % P
    assert (deriv[start == 0] != 0).all()
    return {
        "p": P,
        "primitive": [E[i] for i in primitive],
        "rank": 76,
        "step": lam,
        "kernel_multiplicities": sorted(labels.values()),
        "slope_numerator": sign,
        "germ": deriv.tolist(),
        "cases": reports,
    }


if __name__ == "__main__":
    emit(run)
