"""Physical equality clauses and the signed overlap polynomial, including the triple."""

from collections import Counter

from ._dispatch import Station
from .common import old


def run(times, inputs):
    p = Station()
    D = old("dispatch")
    K = frozenset(map(tuple, D["splits"]))
    Y = frozenset(map(tuple, D["mandatory"]))
    W = frozenset(map(tuple, D["optional"]))
    assert p.active(K) == Y | W
    assert p.audit(K, Y) == p.audit(K, Y | W) == 1010
    flips = []
    for q in sorted(Y | W):
        a, b = p.audit(K, Y ^ {q}), p.audit(K, (Y | W) ^ {q})
        assert a == b and (a == 1010) == (q in W)
        flips.append([q, a])
    U = next(Q for Q, S, v in p.terms if v < 0)
    assert len(U) == 3
    J = frozenset(U | {(4, 319)})
    A = p.active(J)
    triple = []
    for b in range(8):
        S = frozenset(
            q for i, g in enumerate(sorted(U)) if b >> i & 1 for q in p.incoming[g]
        )
        triple.append([b, p.audit(J, S), p.audit(J, S | (A - p.active(U)))])
    classes = sorted(Counter(len(L) for L in p.byname.values()).items())
    return {
        "size": [p.nodes, len(p.parts), len(p.where), len(p.equality)],
        "forced": [[q, sorted(S)] for q, S in sorted(p.equality.items())],
        "refused": sorted(p.fail.items()),
        "class_sizes": classes,
        "base": p.base,
        "terms": sorted([sorted(Q), sorted(S), v] for Q, S, v in p.terms),
        "cube": flips,
        "triple": [sorted(U), triple],
        "audits": p.audit.cache_info().currsize,
    }
