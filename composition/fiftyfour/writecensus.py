"""Exact distributions and extremal witnesses for all through-three-pair write tests."""

from collections import Counter
from itertools import permutations
from math import prod
from subprocess import check_output

import numpy as np

from ..fortyseven.common import get
from ._menus import Planner
from ._prioritysets import build
from ._writecost import bases, binary, hamming, legs
from .splitmixtures import CASES
from .writeplans import KINDS, load

TESTS = (
    "fixed",
    "free",
    "origin",
    "origin_first",
    "physical",
    "physical_first",
    "physical_subset",
    "enhanced",
    "subset",
    "relaxed",
    "subset_first",
    "matching",
)
COMPARE = (
    (0, 1),
    (0, 2),
    (3, 2),
    (4, 2),
    (5, 4),
    (4, 6),
    (1, 7),
    (7, 8),
    (10, 8),
    (1, 11),
    (4, 1),
    (4, 9),
    (6, 8),
    (1, 8),
    (7, 10),
)


def variants(c, H, R):
    P = Planner(c)
    V = Planner(c, True)
    options = {k: load(c, k, H)[1] for k in KINDS}
    ground = [hamming(W, B) for s, W, B in legs(c)]
    assert [s for s, *_ in R] == [s for s, W, B in legs(c)]
    for x in range(P.n):
        D = {k: [p.fee for p in L[x]] for k, L in options.items()}
        D["fixed"] = [P.stop(x, 0).fee]
        D["free"] = [P.stop(x, z).fee for z in range(len(P.Z))]
        D["enhanced"] = [V.stop(x, z).fee for z in range(len(P.Z))]
        D["relaxed"] = [np.concatenate([A[x] for s, A, *_ in R])]
        D["matching"] = [
            np.concatenate([L[x, :, i] for L, i in zip(ground, z, strict=True)])
            for z in P.Z
        ]
        yield [np.array(D[k]) for k in TESTS]


def orbits(c):
    tags, A, _ = bases(len(c))
    seen = set()
    for x, M in enumerate(A):
        if x not in seen:
            orbit = sorted(
                {
                    tags.index(binary(M[list(p)]))
                    for p in permutations(range(len(c)))
                    if all(u == c[i] for i, u in zip(p, c, strict=True))
                }
            )
            assert not seen.intersection(orbit) and x == min(orbit)
            seen.update(orbit)
            yield orbit


def line(seq):
    return " ".join(map(str, seq))


def question(c, F):
    P = Planner(c)
    out = [
        line([len(P.dims), len(TESTS), len(COMPARE)]),
        line(sorted(P.dims)),
        line(j for pair in COMPARE for j in pair),
    ]
    for H in F:
        assert H.min() >= 0 and H.max() < 1000
        out.append(str(len(H)))
        order = sorted(range(len(P.dims)), key=P.dims.__getitem__)
        axis = [j for i in order for j in range(P.pos[i], P.pos[i + 1])]
        out.extend("0 " + line(row.tolist()) for row in H[:, axis])
    return "\n".join(out)


def lookup(F, choice, pos):
    r = [int(H[:, pos + choice].sum(axis=1).min()) for H in F]
    return [*r, *(r[i] - r[j] for i, j in COMPARE)]


def unpack(id, dims):
    p = [0] * len(dims)
    order = sorted(range(len(dims)), key=dims.__getitem__)
    for i in reversed(order):
        id, p[i] = divmod(id, dims[i])
    assert not id
    return p


def census(C, H, R, exe):
    c = tuple(map(int, C))
    P = Planner(c)
    F = list(variants(c, H, R))
    blocks = list(orbits(c))
    raw = check_output(
        [exe], input="\n".join(question(c, F[G[0]]) for G in blocks), text=True
    )
    total = prod(P.dims)
    names = [*TESTS, *(TESTS[a] + "-" + TESTS[b] for a, b in COMPARE)]
    D = {s: Counter() for s in names}
    top = {}
    runs = []
    rows = iter(raw.splitlines())
    for G in blocks:
        x = G[0]
        scores = []
        for i, k in enumerate(names):
            v, index, *hist = map(int, next(rows).split())
            assert sum(hist) == total and v + 1 == len(hist) and hist[v] > 0
            p = unpack(index, P.dims)
            r = lookup(F[x], p, P.base)
            assert v == r[i]
            D[k].update({a: n * len(G) for a, n in enumerate(hist) if n})
            scores.append([v, index, hist[0]])
            if k not in top or top[k][0] < v:
                top[k] = [v, x, p, r[: len(TESTS)]]
        runs.append([G, scores])
    assert not list(rows)
    assert all(sum(A.values()) == total * P.n for A in D.values())
    return {
        "size": total * P.n,
        "runs": runs,
        "prices": {s: sorted(u.items()) for s, u in D.items()},
        "top": top,
    }


def run(times, inputs):
    S = get("writeplans", inputs)
    R = get("projectbills", inputs)
    with build("writecensus", ("-fopenmp",)) as exe:
        return {C: census(C, S[C], R[C], exe) for C in CASES}
