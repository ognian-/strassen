"""Oriented populations in LV's integral coordinates, with signed menu entries."""

from functools import cache

from sympy import ZZ, Matrix
from sympy.matrices.normalforms import smith_normal_decomp

from ..fiftyfive import oddmotion as om


@cache
def setup(m):
    sites, X, _, factors = om.rows(m)
    index = {om.mask(t): j for j, t in enumerate(sites)}
    G = Matrix(
        [
            [
                sum(
                    v * int(X[index[w], i]) for w, v in om.expand(next(iter(o))).items()
                )
                for i in range(len(factors))
            ]
            for o in om.sectors(m)
        ]
    )
    D, U, T = smith_normal_decomp(G, domain=ZZ)
    assert U * G * T == D and abs(T.det()) == abs(U.det()) == 1
    assert list(map(abs, D.diagonal())) == factors
    by_sign, entries = {(0,) * len(factors): 0}, []
    choices = [(len(om.arrange(t)[2]), t, i) for i, t in enumerate(sites)]
    rows = {om.mask(t): tuple(map(int, X[i])) for i, t in enumerate(sites)}
    for price, t, i in sorted(choices):
        a = rows[om.mask(t)]
        if a in by_sign:
            continue
        entries.append((price, t, a))
        by_sign[a] = len(entries)
        by_sign[tuple(-x for x in a)] = -len(entries)
    code = {w: by_sign[a] for w, a in rows.items()}
    for w, a in rows.items():
        assert rows[((1 << (2 * m)) - 1) ^ w] == tuple((-1) ** m * v for v in a)
    return G, factors, T, rows, entries, code


def walk(m, rows, word):
    """Price a word and read the actual changed window at every date."""
    p = list(range(2 * m))
    dist = 0
    for i in word:
        assert 0 <= i < 2 * m - 1
        dist += 1 if p[i] < p[i + 1] else -1
        p[i], p[i + 1] = p[i + 1], p[i]
        s = om.mask((p + p)[i + 1 : i + 1 + m])
        yield dist, rows[s], s, tuple(p)
