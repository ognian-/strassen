"""Private simultaneous demand cuts. Nulls remain open."""

from functools import reduce
from itertools import combinations
from operator import or_

from pysat.solvers import Cadical195

from ..sixtyfour.observations_fortynine import menus, test
from ..sixtyfour.observations_replay import (
    box,
    children,
    cnf,
    nonzero,
    past,
    rights,
    unique,
)
from ._write import emit


def triples(p, U, m):
    W = menus(p, U, m)
    visits = [0] * 64
    for i, w in enumerate(W):
        for t in nonzero(w):
            visits[t] |= 1 << i
    D = {}
    for r in nonzero(box(p) & ~U):
        h = 0
        for t, F in enumerate(children(p)):
            if F >> r & 1:
                h |= visits[t]
        if h and h != (1 << len(W)) - 1:
            D[r] = h
    return (
        (x, y, z)
        for x, y, z in combinations(D, 3)
        if D[x] & D[y] and D[x] & D[z] and D[y] & D[z] and not D[x] & D[y] & D[z]
    )


def trial(T, D, B, flag):
    Q = cnf(T, B, D=D)
    U = unique(T)
    use = [
        rights(p, m, U & box(p))[0] if B[j] == m else range(64)
        for j, (p, m) in enumerate(zip(T, D, strict=True))
    ]
    hits = [0] * 729
    for i, p in enumerate(T):
        for v in use[i]:
            for r in nonzero(children(p)[v]):
                hits[r] |= 1 << (64 * i + v)
    H = []
    for i, p in enumerate(T):
        if B[i] > D[i] and flag:
            outside = ~(((1 << 64) - 1) << (64 * i))
            F = {
                outside & (hits[x] | hits[y] | hits[z])
                for x, y, z in triples(p, U, D[i])
            }
            S = sorted(F, key=lambda m: (m.bit_count(), m))[:256]
            Q.extend([v + 1 for v in nonzero(t)] for t in S)
            H.append([len(F), len(S)])
    with Cadical195(bootstrap_with=Q) as g:
        g.conf_budget(4600 if flag else 7800)
        a = g.solve_limited()
        K = set(g.get_model()) if a else set()
    W = []
    if a:
        R = [[v for v in use[j] if 64 * j + v + 1 in K] for j in range(9)]
        assert list(map(len, R)) == B
        cover = [reduce(or_, [children(p)[v] for v in R[j]]) for j, p in enumerate(T)]
        assert reduce(or_, cover) == (1 << 729) - 1
        W.append(R)
        for i, p in enumerate(T):
            if B[i] > D[i]:
                needs = ((1 << 729) - 1) & ~U & ~reduce(or_, cover[:i] + cover[i + 1 :])
                W.append([i, test(p, U, D[i], R[i], needs)])
    return [a, len(Q), H, W]


def run():
    stock = past(59, "nine")["other"]
    dossiers = []
    for i, (j, k, B, a, *_) in enumerate(past(64, "observations_duties")["records"]):
        if a is False:
            continue
        D = stock[j][2]
        T = tuple(map(tuple, stock[j][1]))
        assert sum(D) == k and sum(B) == 49
        dossiers.append([i, j, B, a, *trial(T, D, B, a)])
    return dossiers


if __name__ == "__main__":
    emit(run)
