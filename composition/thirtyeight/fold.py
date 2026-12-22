"""One universal extension per orientation by simultaneous propagation."""

from ..thirtytwo.fold import BITS, ok
from .common import get, past
from math import prod


def run(times, inputs):
    result = []
    jobs = [j for j in past(35, "packets") if j[0][-1]]
    for t, ((x, y, _), arms, _) in zip(get("fold"), jobs, strict=True):
        G, H = arms[0]["proof"]
        assert t["order"] == [x, y] and len(G) == len(H) == 229 and G[-1] == []
        assert all(len(h) == len(BITS) and all(0 <= v < len(H) for v in h) for h in H)
        M = t["maximal"] + [[]]
        assert all(set(g) <= set(m) for g, m in zip(G, M, strict=True))
        reach = {(i, v) for i, g in enumerate(M) for v in g}
        allowed = list(map(set, M))
        layers = [sorted(reach)]
        for letters in ([x], [y], BITS, BITS):
            reach = {(H[i][BITS.index(e)], v | e) for i, v in reach for e in letters}
            for i, v in reach:
                allowed[i].add(v)
            layers.append(sorted(reach))
        assert all(g and ok(tuple(sorted(g))) for g in allowed)
        result.append(
            dict(
                order=[x, y],
                count=prod(sum(v in g for g in M) for v in range(512)),
                table=H,
                layers=layers,
                outputs=list(map(sorted, allowed)),
            )
        )
    return result
