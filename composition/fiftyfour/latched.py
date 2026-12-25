"""A common table for the three dates at the unrestricted lower bound."""

from collections import Counter
from itertools import permutations

from ._lights import Lights, value

MAIN = "bdefhk"
XOR = "bdefhkomailgjn"
TRI = dict(zip(MAIN, [1, 2, 4, 8, 16, 32]))
TRI.update(o=32, m=0, a=63, g=0, j=0, n=16)


def fix(g):
    import numpy as np
    from scipy.optimize import linear_sum_assignment

    free = []
    for d in (1, 2, 3):
        F = [value(TRI, s) for s in g.classes[d] if set(s) <= TRI.keys()]
        assert len(set(F)) == len(F)
        free.append(set(range(64)) - set(F))
    slots = sorted(free[-1])
    choices = sorted(free[0] & free[1] - {0})
    fixed = [(c, j) for c in "il" for j in "abdfhk"]
    e = TRI["e"]
    best = None
    prices = Counter()
    for r, t in permutations(choices, 2):
        Q = {"i": r, "l": t}

        def cost(c, j, y, Q=Q):
            # Two competing orders. The light e enables this trigger.
            # Without the extra common label the trigger cannot be reached.
            u = Q[c]
            v = TRI[j]
            a = 1 + (u ^ e).bit_count() + (y ^ u).bit_count()
            b = 1 + v.bit_count() + (e ^ v ^ y).bit_count()
            return 100 if max(a, b) > 11 else 1 * (u ^ v != y)

        C = np.array([[cost(c, j, y) for y in slots] for c, j in fixed])
        I, J = linear_sum_assignment(C)
        amount = int(C[I, J].sum())
        if amount >= 100:
            continue
        prices[amount] += 1
        z = (amount, r, t, [slots[j] for j in J])
        if best is None or z < best:
            best = z

    q, r, t, Y = best
    W = dict(TRI, i=e ^ r, l=e ^ t)
    table = g.xortable(W)
    delta = {}
    for (c, j), y in zip(fixed, Y, strict=True):
        if y == e ^ W[c] ^ W[j]:
            continue
        for a, b in [(c, j), (j, c)]:
            # At the i trigger the missing label was 23, so 20 remains.
            # At l the roles reverse.
            b = 23 if b == "a" and c == "l" else g.letter[b]
            s = e ^ W[a]
            act = y ^ table(s, b)
            assert act and delta.setdefault((s, b), act) == act
    assert len(delta) == 2 * q
    return W, delta, sorted(prices.items()), [choices, slots]


def run(times, inputs):
    g = Lights()
    W, D, prices, basis = fix(g)
    add = g.xortable(W)

    def table(s, j):
        return add(s, j) ^ D.get((s, j), 0)

    z = g.buy([0, 0], 6, table, 3, add)
    assert z["price"] == 17
    x = []
    for d, k, A in [
        (2, 5, [0, 1, 2, 4, 8, 16, 16, 3, 23, 12, 12, 0, 0, 0]),
        (2, 6, [0, 1, 2, 4, 8, 16, 16, 32, 33, 32, 32, 0, 0, 0]),
        (3, 7, [0, 1, 2, 4, 8, 16, 16, 32, 64, 33, 52, 32, 32, 8]),
    ]:
        K = dict(zip(XOR, A, strict=True))
        Q = g.buy([0, 0], k, g.xortable(K), d)
        assert Q["price"] == 2 * d + 12 and Q["graph"][-1] == [(1, len(g.nodes))]
        x.append([K, Q])
    common = []
    for date, H in zip(g.dates, g.H, strict=True):
        words = [{w: x for t, w, x in H if t == s} for s in (0, 1)]
        pairs = {tuple(C[w] for C in words) for w in words[0].keys() & words[1].keys()}
        assert len(set.union(*(set(p) for p in pairs))) == 2 * len(pairs)
        common.append([len(date), len(H), sorted(pairs)])
    return {
        "labels": sorted(g.name.items()),
        "shared": common,
        "seed": g.seed,
        "costs": prices,
        "pool": basis,
        "weights": W,
        "patches": sorted([*p, v] for p, v in D.items()),
        "certificate": z,
        "linear": x,
    }
