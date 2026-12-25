"""Price every maintainable subset, with all eligible remaining gate queries."""

from collections import Counter, defaultdict
from itertools import combinations, pairwise

from ._lights import Lights


def rule(g):
    # Prove each needed helper indispensable even with every off-calendar lamp.
    forced = []
    for j in g.axes:
        table = g.update(set(g.ops) - {j})
        bad = {}
        for (c, i), S in table.items():
            for a, b in combinations(S, 2):
                for h in g.axes:
                    if (a ^ b) >> h & 1:
                        bad.setdefault(h, [j, h, c, i, S[a], S[b]])
        forced.extend(bad.values())
    needs = [
        (i, j)
        for j in g.axes
        if (g.ops[j] & g.base).bit_count() >= 2
        for i in g.axes
        if g.ops[j] >> i & 1
    ]
    assert set(needs) == {tuple(w[:2]) for w in forced}
    # These are also sufficient, separately for each chosen lamp.
    for i in g.axes:
        helper = [j for j, t in needs if t == i]
        D = g.update([i, *helper])
        assert all(len({v >> i & 1 for v in S}) == 1 for S in D.values())
    return forced


def live(g):
    X = {}
    for H in g.H[1:]:
        for s, w, x in H:
            M = [g.ready[g.seed[s]]]
            a = g.seed[s]
            for j in w:
                a = g.next[a][j]
                M.append(g.ready[a])
            assert a == x
            X.setdefault(x, set()).add(tuple(b ^ c for b, c in pairwise(M)))
    return X


def scan(g, horizon, missing, fees):
    blocked = Counter()
    data = []
    for mask in range(1 << len(g.axes)):
        p = tuple(j for i, j in enumerate(g.axes) if mask >> i & 1)
        if any(j in p and i not in p for i, j in missing):
            blocked[len(p)] += 1
            continue
        r = sum(1 << j for j in p)
        seed = bool(r & (g.ready[g.seed[0]] ^ g.ready[g.seed[1]]))
        base = len(p) + 8 * seed
        # A query tree with weighted depths needs singleton leaves.
        # Apply the Kraft bound to each mask within its own cell.
        lo = base
        for A in g.dates[1 : horizon + 1]:
            groups = defaultdict(list)
            for x in A:
                groups[g.ready[x] & r].append(x)
            for B in groups.values():
                d = (len(B) - 1).bit_length()
                lo = max(lo, base + 8 * d)
        data.append((lo, p, seed))

    def solve(only):
        best = 999
        paths = []
        scan = Counter()
        for lo, p, seed in sorted(data):
            if seed != only:
                continue
            if lo > best:
                break
            r = sum(1 << j for j in p)
            price = len(p) + 8 * seed
            test = defaultdict(list)
            for k, A in enumerate(g.dates[1 : horizon + 1]):
                for x in A:
                    test[k, g.ready[x] & r].append(
                        (x, max(sum((r & v).bit_count() for v in S) for S in fees[x]))
                    )
            cost = lo
            scan[0] += 1
            for B in sorted(test.values(), key=len, reverse=True):
                while cost <= best:
                    limits = tuple((x, (cost - price - f) // 8) for x, f in B)
                    if g.solvepaid(limits) is not None:
                        break
                    cost += 1
                if cost > best:
                    break
            if cost < best:
                best = cost
                paths = []
            if cost == best:
                paths.append(p)
        p = min(paths)
        init = [sum(g.bit(x, j) << i for i, j in enumerate(p)) for x in g.seed]
        table = {}
        for x, j, y in g.edges:
            c, v = (sum(g.bit(q, k) << i for i, k in enumerate(p)) for q in (x, y))
            assert table.setdefault((c, j), v) == v
        Q = g.buy(init, len(p), lambda c, j: table[c, j], horizon)
        assert Q["price"] == best
        return [best, paths, scan[0], Q]

    return {
        "size": len(data),
        "rejected": sorted(blocked.items()),
        "best": [solve(False), solve(True)],
    }


def run(times, inputs):
    g = Lights()
    forced = rule(g)
    fees = live(g)
    assert len(fees) == sum(map(len, g.dates[1:]))
    rem = [(i, j) for i, j, *_ in forced]
    return {
        "lamps": g.axes,
        "helpers": forced,
        "cuts": [scan(g, h, rem, fees) for h in (2, 3)],
    }
