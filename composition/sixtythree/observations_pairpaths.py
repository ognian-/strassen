"""Recover compulsory pair clauses from minimum paths before asking for a common path."""

from itertools import combinations

from ._write import emit
from .observations_routes import (
    Cadical195,
    CardEnc,
    children,
    nonzero,
    own,
    past,
    unique,
)


def testpair(W, B):
    T = tuple(map(tuple, W))
    M = unique(T)
    A = [[] for _ in range(729)]
    Q = []
    n = 64 * 9
    counts = []
    for j, (p, m) in enumerate(zip(T, B, strict=True)):
        bit = lambda z, j=j: 64 * j + z + 1
        rights = [0] * 64
        states = []
        arcs = own(p, M, m)
        for out in arcs:
            allbits = 0
            for i, z in out:
                after = states[z] if z is not None else 0
                rights[i] |= after
                allbits |= (1 << i) | after
            states.append(allbits)
        use = list(nonzero(states[-1]))
        spare = set()
        for x, y in combinations(use, 2):
            if not (rights[x] >> y & 1 or rights[y] >> x & 1):
                Q.append([-bit(x), -bit(y)])
                spare.add((x, y))
        for x in use:
            for a in nonzero(children(p)[x]):
                A[a].append(bit(x))
        for stride in [1, 4, 16]:
            for selector in (1, 2, 4, 8, 3, 5, 6, 9, 10, 12):
                active = {x for x in use if selector >> ((x // stride) % 4) & 1}
                if not active:
                    continue
                costs = []
                for out in arcs:
                    costs.append(
                        max(
                            int(i in active) + (costs[z] if z is not None else 0)
                            for i, z in out
                        )
                    )
                if costs[-1] >= m or costs[-1] >= len(active):
                    continue
                C = CardEnc.atmost(
                    [bit(x) for x in sorted(active)], bound=costs[-1], top_id=n
                )
                n = max(n, C.nv)
                Q.extend(C.clauses)
        C = CardEnc.atmost([bit(x) for x in use], bound=m, top_id=n)
        n = max(n, C.nv)
        Q.extend(C.clauses)
        counts.append([len(use), len(spare)])
    goals = sorted(set(map(tuple, A)), key=lambda t: (len(t), t))
    with Cadical195(bootstrap_with=Q + list(map(list, goals))) as g:
        g.conf_budget(4200)
        a = g.solve_limited()
        witnesses = []
        if a:
            model = set(g.get_model())
            cover = 0
            for j, p in enumerate(T):
                row = [
                    h
                    for h in range(64)
                    if j * 64 + h + 1 in model
                    and (j * 64 + h + 1) in {x for goal in goals for x in goal}
                ]
                assert len(row) == B[j]
                for h in row:
                    cover |= children(p)[h]
                witnesses.append(row)
            assert cover == (1 << 729) - 1
    return [len(Q), len(goals), counts, a, witnesses]


def run():
    T = past(63, "observations_restore")["fresh"]
    return [
        [j, *testpair(T[j][1], T[j][2])]
        for k, j, _, _, _, R in past(63, "observations_routes")["records"]
        if k == 49 and R[0][1] is None
    ]


if __name__ == "__main__":
    emit(run)
