"""Nonlinear Walsh sections and the demise of a unit at one missing coefficient."""

from itertools import combinations, product

from ..sixtyfour import horizons_polar as P
from ._write import emit


def planes(normals, bit):
    return [
        tuple(i for i in range(8) if P.dot(v, i) != (bit >> r & 1))
        for r, v in enumerate(normals)
    ]


def price(rows):
    ids = [0]
    for r, g in enumerate(rows, 1):
        ids.extend(8 * r + i for i in range(8) if i not in g)
    return P.H.saturation(P.C[ids])


def run():
    x = [0, 0, 0, 4, 0, 2, 1, 7]
    T = []
    omit = planes(P.R, 64)
    for r in P.R:
        z = [(-1) ** P.dot(r, x[i]) for i in range(8)]
        F = [sum((-1) ** P.dot(k, i) * z[i] for i in range(8)) for k in range(8)]
        assert all(F[k] == 0 if k in omit[r - 1] else abs(F[k]) == 4 for k in range(8))
        T.append(F)
    # All plane RHSs, single replacements and actual deletions.
    totals = []
    for a in range(128):
        I, n, m = P.solve(planes(P.R, a))
        assert not I and n > 0 and (m == 0) == (a.bit_count() % 2 == 1)
        totals.append([a, n, m])
    tetra = [t for t in combinations(range(8), 4) if P.reduce(P.xor, t)]
    edits = []
    for r in range(7):

        def replace(v, r=r):
            return [*omit[:r], v, *omit[r + 1 :]]

        counts = []
        for t in tetra:
            a = replace(t)
            I, n, m = P.solve(a)
            assert m == n and n > 0
            counts.append(m)
        measures = [
            price(replace(tuple(sorted([*omit[r], k]))))
            for k in range(8)
            if k not in omit[r]
        ]
        assert measures == [2] * 4
        edits.append([r + 1, counts, measures, price(replace(tetra[r]))])
    # A finite check for every 3x3 matrix in the moment classification.
    images = []
    for c in product(range(8), repeat=3):

        def f(r, c=c):
            return P.reduce(P.xor, (v for j, v in enumerate(c) if r >> j & 1), 0)

        U = {f(i) for i in range(8)}

        def form(y, j):
            a, b = (j // 3, j % 3)
            return ((y >> a) & (y >> b)) & 1

        L = P.lin([(sum(form(v, j) << j for j in range(9)), int(v == 7)) for v in U])
        assert bool(L) == (len(U) < 8)
        row = []
        if len(U) == 8:
            assignment = planes([f(i) for i in P.R], 64)
            I, n, m = P.solve(assignment)
            assert not I and n > 0 and m == 0
            row = [n, m]
        images.append([c, len(U), row])
    # Retain frame contexts and the old pair of edited words.
    prior = P.H.frames()["tables"]
    return {
        "walsh": T,
        "planes": totals,
        "tetra": tetra,
        "replacements": edits,
        "images": images,
        "controller": prior,
    }


if __name__ == "__main__":
    emit(run)
