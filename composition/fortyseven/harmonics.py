"""One further parity insertion after each minimal failing triple."""

from ..fortyfive.harmonics import signals


def analyze(g, *_):
    atoms = sorted({x for x, i, j in g})
    Q = sorted({i for x, i, j in g} | {j for x, i, j in g})
    assert len(Q) == 24
    terms = {}
    for i in range(64):
        v = sum(((x >> i) & 1) << j for j, x in enumerate(atoms))
        full = (1 << len(atoms)) - 1
        if v not in (0, full) and full ^ v not in terms:
            terms.setdefault(v, i)
    assert len(terms) == 36
    from functools import cache

    from ..fortythree.harmonics import coloring
    from .common import get as control

    @cache
    def score(e):
        return coloring(e)[0]

    def check(a, b, m):
        E = [set(), set()]
        for x, i, j in g:
            E[((x & m).bit_count() ^ (x & a == a) ^ (x & b == b)) & 1].add((i, j))
        return [score(tuple(sorted(e))) for e in E]

    out = []
    for a, b, r, layers in control("harmonics"):
        if len(layers) < 4:
            continue
        n, k, A = layers[3]
        assert k == len(A)
        for t in A:
            js = [i for i in terms.values() if not (a | b | r | t) >> i & 1]
            R = [
                [u, v, check(u, v, r | t), [check(u, v, r | t | 1 << j) for j in js]]
                for u, v in [(a, b), (0, b), (a, 0)]
            ]
            assert max(R[0][2]) > 14
            out.append([a, b, r, t, js, R])
    return out


def run(times, inputs):
    return signals(analyze)
