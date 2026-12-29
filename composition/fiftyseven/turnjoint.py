"""Can joint measurements improve the route after paying for each date?"""

from collections import Counter
from itertools import permutations

from ..fortyseven.common import get
from .sixturns import chain, loops, permuting, record

REQUIRES = ("turncost",)


def labels(B, Q, m):
    # The penultimate floor is terminal winding minus one.
    Y = []
    for p in Q:
        i, j, k, l = chain(p)[:4]
        H = Counter(v[i] + 8 * v[j] + 64 * v[k] + 512 * v[l] for v in B)
        Y.append(H)
    assert m == 5
    output = {}
    reflected = 1 + 8 * 2 + 64 * 3 + 512 * 4
    for A in range(1, 16):
        mask = sum(7 << (3 * b) for b in range(4) if A >> b & 1)
        V = {}

        def key(H, reverse, mask=mask, V=V):
            t = Counter()
            for v, a in H.items():
                t[((reflected - v) if reverse else v) & mask] += a
            return V.setdefault(tuple(sorted(t.items())), len(V))

        table = [[key(h, rev) for h in Y] for rev in (0, 1)]
        output[A] = table
    return output


def equalities(keys):
    seen = {}
    bits = 0
    for k, i in enumerate(keys):
        bits |= seen.get(i, 0) << (k * (k - 1) // 2)
        seen[i] = seen.get(i, 0) | 1 << k
    return bits


def state(m):
    perms = list(permutations(range(m)))
    index = {p: i for i, p in enumerate(perms)}
    moves = []
    reorder = []
    for p in perms:
        moves.append(
            [index[p[:k] + (p[k + 1], p[k]) + p[k + 2 :]] for k in range(m - 1)]
        )
        reorder.append([index[tuple(w[i] for i in p)] for w in perms])
    return moves, reorder


def distance(moves):
    D = {0: 0}
    todo = [0]
    for k in todo:
        for i in moves[k]:
            if i not in D:
                D[i] = D[k] + 1
                todo.append(i)
    return D


def search(E, moves, initial, full, fee, lower, cap=12):
    # After an experiment at p, a second immediately consecutive
    # experiment is dominated by acquiring the union at the same price.
    # Launch from home. A strictly better route never has to move
    # before the first measurement (conjugate the free names for open,
    # choose a different start of the closed cycle, then rename).
    costs = []
    D = distance(moves)
    assert len(E[0]) == 15
    for closed in (False, True):
        answer = None
        examined = 0
        for budget in range(lower, cap + 1):
            fail = {}

            def visit(p, V, t, can, fail=fail, closed=closed, budget=budget):
                nonlocal examined
                examined += 1
                if t < (D[p] if closed else 0) + bool(V):
                    return None
                if not V and (not closed or not p):
                    return []
                code = (p, V, can)
                if fail.get(code, -1) >= t:
                    return None
                if V and can:
                    offered = {}
                    for i, H in E[p].items():
                        k = fee(i)
                        if k > t or full and i != 15:
                            continue
                        R = V & H
                        if R != V and (not R or k < t):
                            offered[R] = min(offered.get(R, (100, 0)), (k, i))
                    for R, (k, i) in sorted(
                        offered.items(), key=lambda x: (x[0].bit_count(), x[1])
                    ):
                        seq = visit(p, R, t - k, False)
                        if seq is not None:
                            return [-i, *seq]
                if not p and t == budget:
                    fail[code] = t
                    return None
                for a, q in enumerate(moves[p], 1):
                    seq = visit(q, V, t - 1, True)
                    if seq is not None:
                        return [a, *seq]
                fail[code] = t
                return None

            answer = visit(0, initial, budget, True)
            if answer is not None:
                break
        assert answer is not None
        costs.append([budget, answer, examined])
    return costs


def experiment(L, M, S, orient, mark):
    n = len(M) * (1 + orient)
    allpairs = (1 << (n * (n - 1) // 2)) - 1
    E = [
        {
            k: equalities([v[l][i] for l in range(1 + orient) for i in p])
            for k, v in L.items()
        }
        for p in S
    ]
    classes = [len(set(w[0] + (w[1] if orient else []))) for w in L.values()]
    if not mark and orient:
        assert all(w[0] == w[1] for w in L.values())
        return None
    # The full joint record separates at most 60 possibilities per orientation.
    assert classes[-1] == 60 * (1 + orient)
    assert E[0][15]
    for g in E:
        assert all((g[i] & g[15]) == g[15] for i in g)
    A = search(E, M, allpairs, False, int.bit_count, 3)
    B = search(E, M, allpairs, True, lambda t: 1, 2)
    C = search(E, M, allpairs, True, lambda t: 4, 8)
    for result in (A, B, C):
        for closed, (cost, path, _) in enumerate(result):
            p = 0
            assert cost == sum(
                1 if i > 0 or result is B else (-i).bit_count() for i in path
            )
            R = allpairs
            for i in path:
                if i < 0:
                    R &= E[p][-i]
                else:
                    p = M[p][i - 1]
            assert not R and (not closed or not p)
    return {
        "mark": mark,
        "orient": orient,
        "classes": classes,
        "joint": A,
        "package": B,
        "four_dates": C,
    }


def run(times, inputs):
    base = get("turncost", inputs)
    P, X = loops(6)
    m = 5
    Q = permuting(m)
    M, S = state(m)
    out = []
    for mark in range(2):
        B = [record(P, x) for x in X if not mark or x[0] * 2 < P]
        L = labels(B, Q, m)
        for orient in (False, True):
            d = experiment(L, M, S, orient, mark)
            if not d:
                continue
            U = next(r for r in base if r["case"] == [6, mark, 0, 0])
            d["separate"] = [j["total"] - mark for j in U["amounts"]]
            out.append(d)
    return out
