"""Verify the first long delay by a forward search with literal inversion sums."""

from collections import Counter
from functools import cache

from ..fortyfive.exchange import e
from ..fortyseven.common import get
from .separations import axis
from .silence import SIG


@cache
def advance(state, t):
    l, b, z = state
    j, q = axis(l, t)
    if not j:
        return None
    return q, b + int(j == 2), (z + b * int(j == 1)) % 7


def ready(s, h):
    return s is not None and h - 21 <= s[1] <= 7 and (h != 28 or bool(s[2]))


def run(times, inputs):
    S = get("lookahead", inputs)
    k = next(i for i, _, _, _, dist in S["counts"] if len(dist) > 2)
    case, T = next((c, R) for c, R in S["graphs"] if len(R[k - 1][-1][0]) > 2)
    g = e.graph(tuple(case))
    P = T[k - 1][-1][1]
    W = e.old.spelling(g, P, case[2])
    goal = case[3]
    assert len(W) == k and P[0] == g["root"] and all(a != b for a, b in zip(P, P[2:]))
    R = {}
    for i in range(1, 9):
        S0 = (i, 0, 0)
        for h, t in enumerate(W, 1):
            S0 = advance(S0, t)
            if not ready(S0, h):
                break
        else:
            R[P[-1], P[-2], goal in P, S0] = (0, i)
    start = [(i, list(s)) for (*_, s), (_, i) in R.items()]
    adj = [[] for _ in range(429)]
    for i, j, z in e.edges(tuple(case)):
        adj[i].append((j, g["labels"][i, j][case[2]]))
    sizes = []
    demands = Counter()
    example = None
    for h in range(k + 1, 29):
        sizes.append(len(R))
        B = {}
        for (v, b, hit, s), (w, i) in R.items():
            for j, (u, t) in enumerate(adj[v]):
                if u == b or (u == P[0]) != (h == 28):
                    continue
                if h == 28:
                    if not hit:
                        continue
                    free = tuple(x for x in SIG if ready(advance(s, x), h))
                    demands[free, t] += 1
                    if free and not example:
                        Q = list(P)
                        d = w
                        choices = []
                        for _ in range(h - k - 1):
                            d, a = divmod(d, 6)
                            choices.append(a)
                        for a in reversed(choices):
                            Q.append(adj[Q[-1]][a][0])
                        Q.append(P[0])
                        word = e.old.spelling(g, Q, case[2])
                        assert t == word[-1] and goal in Q and P[0] not in Q[1:-1]
                        assert all(a != b for a, b in zip(Q, Q[2:]))
                        miss = e.old.reading("late1", word)
                        good = e.old.reading("late1", (*word[:-1], free[0]))
                        assert miss[:9] == miss[9:] and good[i] != good[i + 9]
                        example = [Q, list(word), list(free), i, list(miss), list(good)]
                S1 = advance(s, t)
                if ready(S1, h):
                    B[u, v, hit or u == goal, S1] = 6 * w + j, i
        R = B
    assert not R and example is not None
    assert all(t not in q for q, t in demands)
    return {
        "case": case,
        "path": P,
        "letters": list(W),
        "alive": start,
        "depths": [*sizes, 0],
        "last": [[list(w), t, m] for (w, t), m in sorted(demands.items())],
        "conflict": example,
    }
