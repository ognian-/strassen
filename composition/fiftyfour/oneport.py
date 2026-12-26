"""Choose one marked product to split. Every named price has a full lower and upper witness."""

from collections import Counter

from ..fortyseven.common import get
from ._cubics import Table, adj
from ._serialports import Physical, single, tariffs


def offers(D, O):
    E = [tuple(e) for e in D["edges"]]
    G = Table(*adj(E))
    desk = Physical(E, O)
    base = D["exact"][0]
    rows = []
    for i, (u, r) in enumerate(E):
        for c in [0, 1]:
            W = tariffs(G, {(u, r): c})
            A, B, T = W.optimum()
            q = B[0]
            assert q <= base
            # This is optional use of one specified edge. If the floor
            # already equals the old price we can always use the old list.
            order = single(G, u, r, c, q)
            if order is None:
                assert q == base
                rows.append([i, c, A[0], q, T, None])
                continue
            order = [
                ("split", i, 0) if a == "split" else (a, b, t) for a, b, t in order
            ]
            result = desk.replay(order, {i: c}, q)
            result.pop("calls")
            result.pop("partial")
            result.pop("held")
            rows.append([i, c, A[0], q, T, result])
    C = Counter((c, b) for i, c, a, b, t, z in rows)
    return {"edges": E, "base": base, "counts": sorted(C.items()), "rows": rows}


def run(times, inputs):
    S = get("cubics", inputs)
    U = get("rightgaps", inputs)["orders"]
    D = {"cube": S["torus"][0], "gap": S["gap"]}
    for name in ("complete", "cube"):
        D.update({name + str(i): d for i, d in enumerate(S[name][1])})
    return {name: offers(t, U) for name, t in D.items()}
