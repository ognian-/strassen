"""An all-negative path pays for a third possible owner of a clade."""

from collections import Counter
from random import Random
from .common import get, past
from ..thirtythree.stems import named
from ..thirtyfive.readers import cover


def packs():
    q = past(34, "readers")["readers"]
    r = get("readers")
    for j, (w, g) in enumerate(q["packs"]):
        g.extend(r["extra"][j])
        if j < 2 and len(r["fresh"][j]) > len(g):
            q["packs"][j][1] = r["fresh"][j]
    assert cover(q) == r["results"]
    return q


def bound(q):
    A, B, C = [
        {x: i for i, (v, g) in enumerate(G) for x in g[:-1]} for w, G in q["packs"]
    ]
    forced = {i: {A.get(x) for x in B if C.get(x) == i} for i in range(61)}
    assert all(forced.values())
    sets = sorted((sorted(g), i) for i, g in forced.items() if None not in g)

    def pack(rows):
        if not rows:
            return []
        g, i = rows[0]
        take = [(i, g)] + pack([(a, j) for a, j in rows[1:] if set(a).isdisjoint(g)])
        if not any(set(a).intersection(g) for a, j in rows[1:]):
            return take
        return max(take, pack(rows[1:]), key=len)

    disjoint = pack(sorted(sets, key=lambda r: len(r[0])))
    assert len(disjoint) > 19
    seen = [set(), set(), set()]
    costs = []
    for i, x in enumerate(cover(q)["results"][0][3], 1):
        branches = []
        for j, U in enumerate((A, B, C)):
            if x in U and U[x] not in seen[j]:
                seen[j].add(U[x])
                branches.append(j)
        assert 1 in branches and i + len(branches) - 1 <= 80
        costs.append([x, branches])
    return dict(disjoint=disjoint, required=len(disjoint) - 19, path=costs)


def panel(children, fixed, states, f, cut, ban, must, keys):
    rng = Random(37126)
    totals = Counter()
    witnesses = {}
    for _ in range(60000):
        pool = [(a, states[a]) for a in children]
        tree = []
        while len(pool) > 1:
            a, u = pool.pop(rng.randrange(len(pool)))
            b, v = pool.pop(rng.randrange(len(pool)))
            if a | b in ban:
                break
            pool.append((a | b, f.join(u, v)[0]))
            tree.append(a | b)
        else:
            assert must <= fixed | set(tree) and len(fixed | set(tree)) == 94
            v = pool[0][1]
            prices = [
                p + f.empty(v & x).bit_count() - f.empty(x).bit_count()
                for p, x in map(keys.get, range(1, 19))
            ]
            answer = tuple(i for i, p in enumerate(prices, 1) if p == min(prices))
            totals[answer] += 1
            witnesses.setdefault(answer, [prices, tree])
    return [[a, n, witnesses[a]] for a, n in sorted(totals.items())]


def run(times, inputs):
    q = packs()
    return dict(proof=bound(q), trees=named(panel))
