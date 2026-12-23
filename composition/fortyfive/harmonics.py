"""Test two individually admissible insertions against quota fourteen."""

from functools import cache
from itertools import combinations

from ..fortyfour.common import get
from ..fortythree.harmonics import coloring, signals


def predict(g, *_):
    roots = get("harmonics")
    atoms = sorted({x for x, a, b in g})
    cols = {}
    full = (1 << len(atoms)) - 1
    for j in range(64):
        v = sum(((x >> j) & 1) << i for i, x in enumerate(atoms))
        if v not in (0, full) and full ^ v not in cols:
            cols.setdefault(v, j)
    assert len(cols) == 36

    @cache
    def score(edges):
        return coloring(edges)[0]

    out = []
    for a, b, r, n, one in roots["roots"]:

        def check(m):
            E = [set(), set()]
            for x, i, j in g:
                h = (
                    (m & x).bit_count()
                    ^ (a != 0 and (a & x) == a)
                    ^ (b != 0 and (b & x) == b)
                ) & 1
                E[h].add((i, j))
            return [score(tuple(sorted(e))) for e in E]

        root = check(r)
        if max(root) > 14:
            continue
        one = {j: check(r | 1 << j) for j in cols.values() if not (r | a | b) >> j & 1}
        good = [j for j, t in one.items() if max(t) <= 14]
        fails = []
        for i, j in combinations(good, 2):
            pair = check(r | 1 << i | 1 << j)
            if max(pair) > 14:
                fails.append([i, j, one[i], one[j], pair])
                break
        out.append([a, b, r, root, len(good), fails])
        if fails:
            break
    return [out, score.cache_info().currsize]


def run(times, inputs):
    return signals(predict)
