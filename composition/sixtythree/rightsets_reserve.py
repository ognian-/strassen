"""Sharp uniform reserve for physical clients. Nonuniform attendance with repeats."""

from collections import Counter
from functools import reduce
from itertools import combinations
from operator import or_

from ..sixtytwo.rightsets_quotas import FULL, fixed, indices, read
from ._write import emit


# 0 is the event a=1; 1,2,3 are j,k,l.
def event(i, s):
    return sum(
        1 << t
        for t in range(32)
        if (int(t // 8 == 1) if not i else t >> (3 - i) & 1) == s
    )


def rules(C):
    H = C["marginals"]
    N = [sum(H[0]) - H[0][1], H[0][1]]
    rules = {
        (0, 5): [(2, 0), (0, 1)],
        (1, 3): [(3, 0), (1, 0)],
        (1, 4): [(1, 1), (2, 1)],
        (1, 6): [(1, 1), (0, 0)],
        (2, 5): [(3, 1), (0, 0), (2, 1)],
        (3, 4): [(3, 0), (1, 1), (2, 1)],
        (3, 5): [(3, 0), (0, 0), (2, 1)],
        (3, 6): [(3, 0), (0, 0), (1, 1)],
    }
    out = []
    for i, j, U, _ in C["losing"]:
        R = rules[i, j]
        assert len({k for k, _ in R}) == len(R)
        masks = [event(*p) for p in R]
        assert U == (FULL ^ masks[0]) | reduce(int.__and__, masks[1:])
        H0 = [N, *H[1:]]
        sizes = [H0[p][q] for p, q in R]
        gaps = [a - sizes[0] for a in sizes[1:]]
        m, n = [C["masks"][k] for k in (i, j)]
        if m & n:
            use = [min(indices(m & n))]
        else:
            use = list(
                next((t, u) for t in indices(m) for u in indices(n) if (t ^ u) & 1 == 0)
            )
        out.append([i, j, gaps, use])
    assert min(min(g) for _, _, g, _ in out) == 2337
    return out


def marginals(P):
    return [
        [sum(n for v, n in P.items() if v // 8 == a) for a in range(4)],
        *[
            [sum(n for v, n in P.items() if v >> b & 1 == a) for a in range(2)]
            for b in (2, 1, 0)
        ],
    ]


def fill07(H, M):
    # All support in mask pair 0,7 except type 7. Prescribe its entire support once.
    U = M[0] | M[7]
    bank = Counter(indices(U))
    bank[7] = H[0][0]
    cur = marginals(bank)
    V = [a - b for a, b in zip(H[0], cur[0], strict=True)]
    demand = [h[1] - c[1] for h, c in zip(H[1:], cur[1:], strict=True)]
    assert min(demand) > 0 and V[0] == 0
    for i in [1, 0, 2, 3]:
        t = V[i]
        while t > 0:
            s = min([t, *[a for a in demand if a]])
            u = sum((a > 0) << k for a, k in zip(demand, (2, 1, 0), strict=True))
            demand = [max(a - s, 0) for a in demand]
            bank[8 * i + u] += s
            t -= s
    assert marginals(bank) == H
    assert sum(1 << u for u in bank) == U | (1 << 7)
    return bank


def board():
    C = read("rightsets_matrix", 60)["clients"]
    M = C["masks"]
    U = {(i, j): m for i, j, m, _ in C["losing"]}
    assert (U[2, 5] | U[3, 5]) == FULL
    assert [(i, j) for (i, j), m in U.items() if m >> 4 & m >> 12 & 1] == [(2, 5)]
    # For 2338 prescribed clients the unique union 2,5 would force the fifth bit.
    assert C["marginals"][0][1] + 2337 == C["marginals"][3][0]
    assert all(U[1, 6] >> u & 1 for u in indices(event(0, 0) & event(3, 0)))
    bank = fill07(C["marginals"], M)
    paid = fixed(sorted(bank.items()), M)
    support = sum(1 << u for u in bank)
    penalty = min((support & ~m).bit_count() for m in U.values())
    assert penalty == 4 and min(v[2] for v in paid) == 1
    candidates = []
    for i, j in combinations(range(8), 2):
        T = M[i] | M[j]
        if T == FULL or any(not T & ~u for u in U.values()):
            continue
        candidates.append(
            [
                i,
                j,
                25048
                if (i, j) == (4, 6)
                else 51768 - C["capacities"][i] - C["capacities"][j],
            ]
        )
    assert min(v[-1] for v in candidates) == 2021
    controls = []
    for pop, _ in C["examples"]:
        costs = fixed(pop, M)
        controls.append([min(q[k] for q in costs) for k in (3, 2)])
    return {
        "rules": rules(C),
        "controls": controls,
        "other": candidates,
        "support": sorted(bank.items()),
        "prices": paid,
        "minimum": penalty,
    }


def minimal(E, S):
    # Given the support, the least repetitions hit each tight competitor.
    best = {}
    checked = Counter()
    for v in range(1, 1 << len(E)):
        edges = [e for i, e in enumerate(E) if v >> i & 1]
        A = sum(e[0] for e in edges)
        t = min((A & y).bit_count() for y in S)
        if not t:
            continue
        active = sorted({x for _, p in edges for x in p})
        key = t, len(active)
        checked[key] += 1
        if key in best and len(edges) >= best[key][0]:
            continue
        tight = {A & y for y in S if (A & y).bit_count() == t}
        T = reduce(or_, tight)
        candidates = [(b, p) for b, p in edges if T & b]
        for k in range(1, len(candidates) + 1):
            solved = False
            for L in combinations(candidates, k):
                B = sum(b for b, p in L)
                if not all(B & r for r in tight):
                    continue
                P = sorted([p for b, p in edges] + [p for b, p in L])
                costs = [
                    sum(1 for b, p in edges if y & b) + sum(1 for b, p in L if y & b)
                    for y in S
                ]
                assert min(costs) > t
                entry = [
                    len(P),
                    P,
                    sorted(Counter(x for p in P for x in p).items()),
                    costs,
                ]
                best[key] = min(entry, best.get(key, entry))
                solved = True
                break
            if solved:
                break
    return [[*k, checked[k], *v] for k, v in sorted(best.items())]


def attendance():
    L = read("rightsets_clients", 61)["clients"]
    E = [(1 << i, v) for i, v in enumerate(L) if len(v) == 2]
    allbits = sum(b for b, _ in E)
    trials = {}
    rows = []
    for h, mode, R in read("rightsets_quotas", 62)["clients"]["competitors"]:
        assert all(not q & ~allbits for q in R)
        if tuple(R) not in trials:
            trials[tuple(R)] = minimal(E, R)
        P = trials[tuple(R)]
        assert min((q & allbits).bit_count() for q in R) == 2
        tight = [q for q in R if q.bit_count() == 2]
        assert len(tight) == 2 and not (tight[0] & tight[1])
        rows.append([h, mode, P, [[p for b, p in E if t & b] for t in tight]])
    return rows


def run():
    return {"matrix": board(), "attendance": attendance()}


if __name__ == "__main__":
    emit(run)
