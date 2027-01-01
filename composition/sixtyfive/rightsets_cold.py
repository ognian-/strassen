"""Reopen the whole fourth and fifth read in the cold branch of service 85."""

from collections import Counter
from functools import cache
from itertools import chain

from ..sixtyfour.rightsets_menu import bins, catalogue, fragments, m
from ._write import emit


def recover(M, entry, index):
    s, target, a, price, Y, V = entry
    X = fragments(M, V)
    g = M.fork(M.top, V[0])[index]
    assert not g & target and Y[index] == [36, 264]
    peak = sum(s[2])

    def step(state, z, k):
        h, i, d, U, w, c, q, H = state
        reset = bool(z & U)
        cost, marked, edits, _, nc, nd = m.options(z, w, c, q, reset, 6 - d, M.b, k, 0)
        if marked or H + cost > peak:
            return []
        return edits, [
            (y, i, d + 1, z if reset else U | z, k, nc, nd, H + cost)
            for y in M.fork(h, z)
        ]

    def switch(state, i):
        return state[:1] + (i,) + state[2:]

    root = (M.top, 2, 1, 0, 1, 0, 3, 0)
    seq = iter(X[index])
    calls = []

    def collect(state):
        z = next(seq)
        if z == -2:
            return [-2, *(collect(switch(state, i)) for i in (0, 1))]
        if not z:
            return [0]
        k = next(seq)
        if state[2] == 4:
            calls.append(state)
        e, R = step(state, z, k)
        assert e == 0
        return [z, k, *(collect(t) for t in R)]

    tree = collect(step(root, *V[:2])[1][index])
    assert next(seq, None) is None and calls

    @cache
    def solve(state, z):
        h, i, d, *_ = state
        if i == 2 and M.disclosed(h):
            V0 = [solve(switch(state, j), z) for j in (0, 1)]
            if not all(V0):
                return None
            return sum(e for e, P in V0), (-2, *chain.from_iterable(P for e, P in V0))
        if i < 2 and M.d(h, i):
            return 0, (0,)
        if d > 5:
            return None
        best = None
        for v in (z,) if z else M.masks:
            if v & ~M.live(h) or not M.fork(h, v):
                continue
            for k in range(4):
                p = step(state, v, k)
                if not p:
                    continue
                edits, R = p
                arms = [solve(t, 0) for t in R]
                if not all(arms):
                    continue
                E = edits + sum(e for e, P in arms)
                W = (E, (v, k, *chain.from_iterable(P for e, P in arms)))
                if not E:
                    return W
                best = W if best is None else min(best, W)
        return best

    def replace(node, d, cuts):
        v = node[0]
        if not v:
            return [0]
        if v == -2:
            return [-2, *(q for w in node[1:] for q in replace(w, d, cuts))]
        if d == 4:
            return list(next(cuts)[1])
        return [v, node[1], *(q for w in node[2:] for q in replace(w, d + 1, cuts))]

    valid = []
    logged = []
    failed = Counter()
    for z in range(1, 1024):
        for j, t in enumerate(calls):
            if not M.fork(t[0], z):
                failed["dead", j] += 1
                break
        else:
            valid.append(z)
            L = [solve(state, z) for state in calls]
            if not all(L):
                failed["tariff", L.index(None)] += 1
                continue
            edits = sum(e for e, P in L)
            P = replace(tree, 2, iter(L))
            W = V[:2] + list(chain.from_iterable([*X[:index], P, *X[index + 1 :]]))
            val, H, _ = bins(M, s, target, a, W)
            assert val == price + edits and H[index] == [36, z]
            logged.append([z, edits, P])
    assert any(z == 264 and not e for z, e, _ in logged)
    return {
        "calls": calls,
        "eligible": valid,
        "failed": sorted(failed.items()),
        "answers": logged,
        "price": price,
        "peak": peak,
    }


def run():
    M = m.Game()
    info, _prior = catalogue(M)
    menu = m.read("rightsets_menu", 64)
    e = info[85]
    assert e[0][0][-1] == 596 and e[0][-1][-1] == 1 and e[3] == 5
    control = [(i, r[2], r[3], r[0]) for i, r in enumerate(info[:11])]
    return {
        "controls": control,
        "bank": len(info) - 11,
        "named": sum(t[3] < 999 for t in info[11:]),
        "old": menu["menus"],
        "reopened": recover(M, e, len(e[4]) - 1),
    }


if __name__ == "__main__":
    emit(run)
