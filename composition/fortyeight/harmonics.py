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
    from itertools import combinations

    from ..fortythree.harmonics import coloring
    from .common import old

    @cache
    def score(e):
        return coloring(e)[0]

    def check(a, b, m):
        E = [set(), set()]
        for x, i, j in g:
            E[((x & m).bit_count() ^ (x & a == a) ^ (x & b == b)) & 1].add((i, j))
        return [score(tuple(sorted(e))) for e in E]

    out = []
    for a, b, r, t, js, _ in old("harmonics"):
        orig = [i for i in range(64) if t >> i & 1]
        assert len(orig) == 3
        log = []
        for drop, insert in ((1, 0), (1, 1), (2, 2)):
            count = 0
            witness = None
            for D in combinations(orig, drop):
                for B in combinations(js, insert):
                    m = r | (t ^ sum(1 << j for j in D)) | sum(1 << j for j in B)
                    count += 1
                    if max(check(a, b, m)) <= 14:
                        E = [set(), set()]
                        for x, i, j in g:
                            E[
                                ((x & m).bit_count() ^ (x & a == a) ^ (x & b == b)) & 1
                            ].add((i, j))
                        witness = [D, B, [coloring(tuple(sorted(e))) for e in E]]
                        break
                if witness:
                    break
            log.append([count, witness])
        out.append([a, b, r, t, log])
    return out


def run(times, inputs):
    return signals(analyze)
