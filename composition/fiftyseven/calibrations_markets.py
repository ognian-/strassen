"""Selling installed readers and prefix trees at different decision dates."""

from collections import Counter
from fractions import Fraction as Q
from itertools import pairwise, product

from ..fiftysix.paidshift import regime
from ..fiftysix.sharednodes import GROUPS, PAIRS
from ..fortyseven.common import past


def book(walk, c):
    T = walk["traces"]
    # Rebuild live slots by physical address, including node depth.
    words = [list(map(int, q)) for q in walk["request"].split("/")]
    h = walk["fees"][1]
    paid = []
    for i, (walks, _, _, nodes) in enumerate(T):
        for j, q in enumerate(walks):
            assert [v for v, d, m in nodes if m >> j & 1] == q
        offers = []
        for j, d, m in nodes:
            missing = sum(1 << l for l in range(3) if m >> l & 1 and words[l][d] != j)
            offers.append(tuple(-h if missing & p == p else 0 for p in PAIRS))
        paid.append(offers)
        for t, slots, vals, _ in walk["sets"]:
            if t == i:
                assert vals == [
                    walk["gross"][i] + min([0] + [offers[k][j] for k in slots])
                    for j in range(3)
                ]

    def quotes(B):
        prices = []
        for i, X in enumerate(paid):
            # Second disclosure names the node after the tree is fixed.
            # Also offer a fixed single node without a disclosure charge.
            fixed = min(max(v[j] for j in B) for v in X)
            named = max(min(v[j] for v in X) for j in B) + c
            prices.append(walk["gross"][i] + min(fixed, named))
        return prices

    menus = [[quotes(block) for block in g] for g in GROUPS]
    prices = [max(min(a) for a in b) for b in menus]
    if c == 0:
        assert prices == walk["prices"]
    tests = []
    for B, C in zip(menus[1], menus[2], strict=True):
        payments = {}
        for i, j in product(range(len(T)), repeat=2):
            k = 0
            for x, y in zip(T[i][3], T[j][3]):
                if x != y:
                    break
                k += 1
            for a in range(k + 1):
                payments[a] = min(
                    payments.get(a, (10**10,)),
                    (max(B[i] - min(B), C[j] - min(C)), i, j),
                )
        tests.append({"prices": [min(B), min(C)], "regret": list(payments.values())})
    return [c, prices, tests]


def shifts():
    rows = []
    for k, joint, t in product(
        range(11), [False, True], [Q(0), Q(1, 8), Q(1, 4), Q(1, 2), Q(7, 8)]
    ):
        r = k + t
        l = Q(1, 4)
        raw = regime(11, r, -l, l, joint)
        for eta in {Q(0), min(l, t), min(l, t + Q(1, 64)), l}:
            split = regime(11, r, -eta, l, joint)
            assert split == regime(11, r, -l, eta, joint)
            if t < eta:
                assert regime(11, r, -eta, eta, joint) == raw == split
            if t < l and eta <= t:
                assert split == regime(11, r, 0, l, joint)
            if t >= l:
                assert split == raw
            if split != raw:
                assert eta <= t < l
                rows.append([k, joint, str(t), str(eta), raw, split])
    return sorted(rows)


def dates():
    data = past(55, "latebank")["fronts"]
    old = past(53, "overlaps")["cases"]
    # Aggregate only. After j delayed launches the rest are early.
    groups = Counter()
    sample = []
    for k, u, v, stop, d, pad, _, early, late in data:
        m = (old[k][0] | 32).bit_count() * (2 * (d + pad) + 1)
        gain = late[-1][1] - early[-1][1]
        assert gain >= 0
        j0 = 2 * m // gain + 1 if gain else 0
        h = 2 * m + 1
        e = early[-1][1]
        z = late[-1][1]
        costs = [j * z + (h - j) * e for j in range(h + 1)]
        assert all(y - x == gain for x, y in pairwise(costs))
        assert [j for j, a in enumerate(costs) if a > h * e + 2 * m] == (
            list(range(j0, h + 1)) if gain else []
        )
        groups[stop, d, pad, gain, j0] += 1
        if k == 80 and stop and d == 5 and pad and (u, v) == (3, 6):
            sample = [h, m, e, z, costs, h * e + 2 * m]
    return [[*k, n] for k, n in sorted(groups.items())], sample


def run(times=None, inputs=None):
    data = past(56, "sharednodes")["walks"][:26]
    info = [[book(w, c) for c in (0, 1, 11, 12)] for w in data]
    return {"jets": info, "phase": shifts(), "dates": dates()}
