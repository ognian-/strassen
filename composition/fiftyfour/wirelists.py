"""A common unassisted integral encoder with optimal rank and worst column support."""

from collections import defaultdict
from itertools import combinations

from ._angular import log_digest
from ._tuplereads import census, unpack
from ._wirelists import audit, edge_table, inverse, names


def verify(L, g):
    _b, _o, m = g
    d = max(len(F) for t, F in L)
    N, C, trial = names(L, m)
    k = len(C)
    assert k >= d and min(N.values()) == 1 and max(N.values()) == k
    # Each edge of the lower clique must be witnessed by a real list.
    seen = defaultdict(set)
    target = set(C)
    for t, F in L:
        assert len({N[x] for x in F}) == len(F)
        U = target.intersection(F)
        for x in U:
            seen[x].update(U)
    assert all(y in seen[x] for x, y in combinations(C, 2))
    if k == d:
        A = {x: (0, i) for x, i in N.items()}
    else:
        A = edge_table(L, d, 0)
        assert A
    size = max(int(a > 0) + 1 for a, z in A.values())
    assert size == 1 + (k > d)
    largest = 0
    hist = 0
    for t, F in L:
        D = inverse(F, A, d)
        if k > d:
            audit(F, A, D)
        else:
            assert all(D[x] == (1, 1 << N[x]) for x in F)
        largest = max(largest, max(w.bit_count() for z, w in D.values()))
        hist += sum(w.bit_count() for z, w in D.values())
    return {
        "menu": g,
        "list": d,
        "colours": k,
        "writes": size,
        "trial": trial,
        "max_read": largest,
        "sum_read": hist,
        "columns": len(A),
        "list_count": len(L),
        "clique": [unpack(x, m) for x in C] if k > d else None,
        "names": log_digest(sorted(N.items())),
        "edges": log_digest(sorted(A.items())),
    }


def run(times, inputs):
    _, frames, _ = census()
    result = []
    for (b, o, j, m), L in sorted(frames.items()):
        if not j:
            result.append(verify(L, (b, o, m)))
    return {"menus": result, "strict": sum(z["writes"] == 2 for z in result)}
