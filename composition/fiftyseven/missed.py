"""A paid dated record, one unreliable bit, and an operation named later."""

from collections import Counter, defaultdict
from functools import cache
from itertools import product

from ..fortyseven.common import get

REQUIRES = ("freecut",)


def double(s, i):
    a = list(s)
    a[i] *= 2
    return tuple(a)


def truth(s):
    x, y, r = s
    return int(x + y == r), int(x * y == r)


def offers(measured, options, home):
    # Every first distinguishing action is a probe of one possible
    # half-duration. Its positive branch is unique. In a negative branch
    # the probed cursor can be finished independently.
    possible = tuple(sorted(options))

    def letter(i):
        s = options[i]
        a, b = truth(s)
        return a, b, a + 2 * b, i

    at = {i: letter(i) for i in possible}

    @cache
    def cost(J, role):
        if len({at[i][role] for i in J}) == 1:
            return 0
        return min(pay(J, i, role) for i in J if i >= 0)

    def pay(J, i, role):
        return measured[i] // 2 * (1 + int(home)) + cost(
            tuple(j for j in J if j != i), role
        )

    P = [cost(possible, a) for a in range(4)]
    if not P[3]:
        return P, None
    forced = [[i, *(pay(possible, i, r) for r in range(4))] for i in possible if i >= 0]
    assert all(v == min(z[r + 1] for z in forced) for r, v in enumerate(P) if v)
    if not min(P[:2]):
        return P, None
    regret = min(max(R[1] - P[0], R[2] - P[1]) for R in forced)
    return P, [regret, forced]


def summary(D, known=False, single=0):
    width = Counter({1: single})
    price = [Counter({(0, 0, 0, 0): single}) for _ in range(2)]
    live = Counter()
    switch = []
    free = []
    for word, G in sorted(D.items()):
        s = word[0] if known else word
        width[len(G)] += 1
        S, j = offers(s, G, False)
        H, k = offers(s, G, True)
        price[0][tuple(S)] += 1
        price[1][tuple(H)] += 1
        if S[3] > 0 and not S[2]:
            free.append(s)
        if j:
            live[j[0], k[0]] += 1
            if max(j[0], k[0]) > 0:
                switch.append(
                    [s, [[i, a, truth(a)] for i, a in sorted(G.items())], S, H, j, k]
                )
    assert sum(width.values()) == sum(price[0].values())
    return {
        "histogram": sorted((v, n) for v, n in width.items() if n),
        "records": sum(width.values()),
        "histories": sum(n * v for n, v in width.items()),
        "fees": [
            {
                "separate": [sum(n * r[j] for r, n in p.items()) for j in range(4)],
                "peaks": [max(r[j] for r in p) for j in range(4)],
            }
            for p in price
        ],
        "pending": [[a, b, n] for (a, b), n in sorted(live.items())],
        "late": switch,
        "common": len(free),
        "example": min(free, default=None),
    }


def board(V):
    silent = defaultdict(dict)
    known = defaultdict(dict)
    clear = []
    singles = 0
    count = 0
    for s in product(V, repeat=3):
        clear.append(s)
        for i, v in enumerate(s):
            t = double(s, i)
            count += v
            silent[t][i] = s
            known[t, i, v][i] = s
            # At every other erasure date the displayed duration is
            # genuine. Only the exact midpoint can mimic a missed one.
            singles += v - 1
            if not v % 2:
                known[s, i, v // 2][-1] = s
                singles -= 1
    K = summary(known, True, singles)
    assert K["histories"] == count
    positive = summary(silent)
    assert positive["histories"] == 3 * len(clear)
    for s in clear:
        silent[s][-1] = s
    optional = summary(silent)
    assert optional["histories"] == 4 * len(clear)
    return {"erased": K, "missed": positive, "at_most": optional}


def run(times, inputs):
    return [dict(size=q["size"], **board(q["layers"])) for q in get("freecut", inputs)]
