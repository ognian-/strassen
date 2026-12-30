"""Redesign all second addresses. Is one later common purchase sufficient?"""

from functools import reduce
from itertools import combinations
from operator import and_, or_

from ..fiftyfour._reserve import P
from ..fiftyseven.calibrations_spares import extend
from ..fiftysix.sparebits import TRI, H, O, U, allowed
from ..fortyseven.common import past


def masks(labels):
    money = sum(1 << j for j in range(len(P)) if j not in labels)
    E = {
        t: extend(tuple(labels[j] for j in U if j not in t)) & money
        for t in combinations(U, 4)
    }

    def ext(t):
        return [E[tuple(sorted((*t, k)))] for k in U if k not in t]

    repair = {t: money if allowed(t) else reduce(or_, ext(t)) for t in TRI}
    single = {
        p: reduce(and_, (repair[tuple(sorted((*p, j)))] for j in U if j not in p))
        for p in combinations(U, 2)
    }
    wild = {t: reduce(and_, ext(t)) for t in TRI if allowed(t)}
    return money, single, wild


def design(money, single, wild):
    if any(not m & money for m in single.values()):
        return None
    # Every compulsory pair buys its best private fallback. Extra
    # addresses are needed only at its endpoints in one colour.
    edges = [*combinations(O, 2), H]
    options = []
    wants = [tuple(sorted((i, h))) for i in O for h in H]
    for j, p in enumerate(edges):
        for k in O if p == H else H:
            t = tuple(sorted((*p, k)))
            m = wild.get(t, 0) & money
            if m:
                cover = sum(1 << i for i, q in enumerate(wants) if set(q) <= set(t))
                assert cover.bit_count() == 2
                options.append((j, t, cover, m))

    def fill(unmet, open_):
        if not unmet:
            return []
        pool = [i for i in options if open_ >> i[0] & 1]
        offer = min(
            (
                [i for i in pool if i[2] >> j & 1]
                for j in range(len(wants))
                if unmet >> j & 1
            ),
            key=len,
        )
        for i in offer:
            u, t, M, m = i
            a = fill(unmet & ~M, open_ ^ (1 << u))
            if a is not None:
                return [(u, t, M & unmet, m)] + a

    solution = fill((1 << len(wants)) - 1, (1 << len(edges)) - 1)
    if solution is None:
        return None
    leaves = []
    for j, p in enumerate(edges):
        t, c, m = next(
            ((t, c, m) for u, t, c, m in solution if u == j),
            (next(t for t in wild if set(p) <= set(t)), 0, single[p] & money),
        )
        W = [p] + [w for i, w in enumerate(wants) if c >> i & 1]
        leaves.append([t, W, (m & -m).bit_length() - 1])
    assert sorted(p for t, W, m in leaves for p in W) == list(combinations(U, 2))
    return leaves


def solve(labels):
    money, single, wild = masks(labels)

    def cheapest(mask):
        return min(P[i] for i in range(len(P)) if mask >> i & 1)

    lower, key = max((cheapest(mask), p) for p, mask in single.items())
    points = []
    for cap in sorted({p for p in P if p >= lower}):
        palette = [i for i, p in enumerate(P) if p <= cap and money >> i & 1]
        ans = design(sum(1 << i for i in palette), single, wild)
        points.append([cap, len(palette)])
        if ans:
            break
    assert ans and cap <= 3377
    # Lex minimum named palette size up to the exhibited installation.
    witness = {m for t, W, m in ans}
    for size in range(1, len(witness) + 1):
        for choice in combinations(palette, size):
            proposal = design(sum(1 << i for i in choice), single, wild)
            if proposal:
                return {
                    "lower": [lower, key],
                    "thresholds": points,
                    "palette": choice,
                    "leaves": proposal,
                }
    raise AssertionError


def run(times, inputs):
    hist = past(56, "sparebits")
    results = [solve(labels) for labels, _ in hist["banks"]]
    extend.cache_clear()
    return results
