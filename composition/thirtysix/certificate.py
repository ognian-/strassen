"""Tight packing, forced arrivals and an empty shared transition domain."""

from .common import get
from ..thirtytwo.fold import BITS, replay, ok
from itertools import combinations, product
from functools import cache


def certify(job, mandatory=None):
    (x, y, _), arms, _ = job
    groups, go = arms[0]["proof"]
    assert len(groups) == 229 and groups[-1] == []
    for arm in arms:
        if arm["proof"] is None:
            continue
        G, H = arm["proof"]
        replay(x, y, G, H)
    g = groups[:-1] if mandatory is None else mandatory

    @cache
    def domain(p):
        return {i for i, G in enumerate(g) if ok(tuple(sorted(set(G) | set(p))))}

    def image(p, e):
        return tuple(sorted({v | e for v in p}))

    Q = (391, 422)
    D = domain(Q)
    spare = g.index([121])
    core = sorted(D - {spare})
    assert len(core) == 13 and spare in D
    V = sorted(v for i in core for v in g[i])
    assert len(set(V)) == len(V) == 14 and list(Q) in g
    for v in V:
        assert v | x | y == v and domain((v,)) == D
        assert not domain((121 | x, v))
    # Each edge is a certificate of a forbidden shared state after xy.
    separators = []
    for a, b in combinations(V, 2):
        bad = next(
            (
                [e, f]
                for e, f in product(BITS, repeat=2)
                if not domain((a | e | f, b | e | f))
            ),
            None,
        )
        if (a, b) == Q:
            assert bad is None
        else:
            assert bad is not None
            separators.append([a, b, *bad])
    routes = []
    for e in [16, 64]:
        p = image(Q, e)
        assert domain(p) == D and not domain((*p, 121 | x))
        rows = []
        for v in V:
            bad = next((f for f in BITS if not domain(image((*p, v), f))), None)
            rows.append([v, bad])
        (u,) = [v for v, bad in rows if bad is None]
        assert u == {16: 407, 64: 486}[e]
        # At this state the letter 8 serves both p and the earlier u.
        pair = image(p, 8)
        assert domain(pair) == D
        a = u | 8
        forbidden = []
        for v in V:
            f = next(f for f in BITS if not domain((a | f, v | f)))
            forbidden.append([v, f])
        routes.append([e, p, rows, u, pair, a, forbidden, sorted(domain((121 | x, a)))])
    # Both singletons have to land at [121], with one suffix left.
    a, b = [r[5] for r in routes]
    assert (a, b) == (415, 494)
    assert not domain((a | 16, b | 16)) and sum(not r[-1] for r in routes) == 1
    return dict(
        order=[x, y],
        hosts=core,
        vertices=V,
        spare=spare,
        edges=separators,
        routes=routes,
        clash=[16, a | 16, b | 16],
    )


def run(times, inputs):
    return [certify(q) for q in get("packets") if q[0][2]]
