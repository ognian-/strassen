"""Integer measurements of changes of polarization on six or eight projective lines."""

from itertools import combinations, pairwise

from sympy import ZZ, Matrix, diag
from sympy.matrices.normalforms import smith_normal_form

from ..fiftynine.middle import diagrams
from .calibrations import save


def matrix(n):
    rows = list(combinations(range(2 * n), n))
    K = Matrix(
        [
            [
                (-1) ** sum(b in s for a, b in d)
                if all((a in s) != (b in s) for a, b in d)
                else 0
                for d in diagrams(n)
            ]
            for s in rows
        ]
    )
    return rows, K


def plans(n, rows):
    if n == 3:
        triple = [s for s in rows if sum(x >= 3 for x in s) == 1]
        return [
            ([3], [s for s in triple if 3 not in s]),
            ([3, 4], triple),
            ([3, 4, 5], triple),
        ]
    C = [0, 1, 7, 5, 2, 0]
    B = [3, 4, 6]
    cuts = [{i, j, a, b} for i, j in pairwise(C) for a, b in combinations(B, 2)]
    use = []
    for h in (0, 1):
        ps = [tuple(sorted(set(range(8)) - s if h in s else s)) for s in cuts]
        use.append(ps)
    triple = [s for s in rows if 0 in s and sum(x >= 5 for x in s) <= 1]
    return [([0], use[0]), ([0, 1], sorted(set(use[0] + use[1]))), ([5, 6, 7], triple)]


def certificate(rows, K, heavy, ps):
    profiles = []
    for j in heavy:
        light = [i for i, s in enumerate(ps) if j not in s]
        det = {}
        for B in combinations(light, K.cols):
            d = int(K[[rows.index(ps[i]) for i in B], :].det(method="domain-ge"))
            if abs(d) == 1:
                det[tuple(i for i in light if i not in B)] = d
        assert set(light) == set().union(*det)
        profiles.append([[*u, v] for u, v in det.items()])
    return {"heavy": heavy, "panel": ps, "bases": profiles}


def calc(n):
    rows, K = matrix(n)
    J = K[::-1, :]
    G = K.T * J
    assert J == (-1) ** n * K
    deletion = Matrix(
        [
            [int(set(s) < set(t)) for t in rows]
            for s in combinations(range(2 * n), n - 1)
        ]
    )
    assert (deletion * K).is_zero_matrix
    assert K.rows - deletion.rank() == K.cols

    def move(j):
        return diag(*(1 + int(j in s) for s in rows)) * K

    A = move(0)
    W = move(1)
    assert A.T * A[::-1, :] == 2 * G
    assert A.row_join(W).rank() == A.row_join(K).rank() == 2 * K.cols
    split = K[[i for i, s in enumerate(rows) if (0 in s) != (1 in s)], :]
    common = K[[i for i, s in enumerate(rows) if (0 in s) == (1 in s)], :]
    return {
        "n": n,
        "gram": G.tolist(),
        "smith": list(smith_normal_form(G, domain=ZZ).diagonal()),
        "split": split.rank(),
        "common": common.rank(),
        "plans": [certificate(rows, K, h, p) for h, p in plans(n, rows)],
    }


def run():
    return [
        {
            **c,
            "gram": [list(map(int, r)) for r in c["gram"]],
            "smith": [abs(int(x)) for x in c["smith"]],
        }
        for c in map(calc, (3, 4))
    ]


if __name__ == "__main__":
    save(run())
