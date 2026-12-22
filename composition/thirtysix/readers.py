"""Repack the two largest tie classes with previously unused cherries."""

from .common import past
from ..thirtythree.stems import named
from ..thirtyfive.readers import cover
from random import Random
from itertools import combinations


def panel(children, fixed, states, f, cut, ban, must, keys):
    old = past(34, "readers")["readers"]
    packs = old["packs"]
    forbidden = [set(x for p, g in G for x in g[:-1]) for w, G in packs]
    seen = [set(s) for s in forbidden]
    extra = [[], [], []]
    rng = Random(36126)

    def comb(g):
        u = g[0]
        for a in g[1:]:
            u |= a
            if u in seen[j] or u in ban:
                return False
            additions.append(u)
        return True

    def join(g):
        u = g[0]
        for a in g[1:]:
            nodes[u | a], _ = f.join(nodes[u], states[a])
            u |= a
        return u

    for t in range(500000):
        j = t % 3
        seq = list(children)
        rng.shuffle(seq)
        k = 1 if t % 5 == 0 else rng.randrange(3, 16)
        additions = []
        if not comb(seq[:k]) or not comb(seq[k:]):
            continue
        additions.append(cut)
        nodes = {**states}
        left, right = join(seq[:k]), join(seq[k:])
        v, _ = f.join(nodes[left], nodes[right])
        prices = [
            p + f.empty(v & x).bit_count() - f.empty(x).bit_count()
            for p, x in map(keys.get, range(1, 19))
        ]
        if [i for i, c in enumerate(prices, 1) if c == min(prices)] != packs[j][0]:
            continue
        assert must <= fixed | set(additions) and len(fixed | set(additions)) == 94
        seen[j].update(additions[:-1])
        extra[j].append([prices, additions])
    # Build new, mutually disjoint packs in each tie class. A comb
    # uses one singleton-complement and a cherry, or two cherries.
    fresh = []
    for j in (0, 1):
        pool = set(combinations(sorted(children), 2))
        used = set()
        members = []
        for t in range(120000):
            lone = [x for x in children if (cut ^ x) not in used]
            if not pool:
                break
            one = rng.choice(sorted(pool))
            rest = [z for z in children if z not in one]
            possible = [x for x in lone if x in rest]
            if possible and t < 8000:
                u = rng.choice(possible)
                L = [u]
                rest.remove(u)
                rng.shuffle(rest)
                R = [*one, *rest]
                cs = [one]
            else:
                pairs = sorted(p for p in pool if not set(p) & set(one))
                if not pairs:
                    continue
                two = rng.choice(pairs)
                rest = [z for z in rest if z not in two]
                rng.shuffle(rest)
                h = rng.randrange(len(rest) + 1)
                L = [*one, *rest[:h]]
                R = [*two, *rest[h:]]
                cs = [one, two]
            additions = []
            seen[j] = used
            if not comb(L) or not comb(R):
                continue
            additions.append(cut)
            nodes = {**states}
            left, right = join(L), join(R)
            v, _ = f.join(nodes[left], nodes[right])
            prices = [
                p + f.empty(v & x).bit_count() - f.empty(x).bit_count()
                for p, x in map(keys.get, range(1, 19))
            ]
            if [i for i, c in enumerate(prices, 1) if c == min(prices)] != packs[j][0]:
                continue
            assert must <= fixed | set(additions) and len(fixed | set(additions)) == 94
            used.update(additions[:-1])
            members.append([prices, additions])
            pool.difference_update(cs)
        fresh.append(members)
    return extra, fresh


def run(times, inputs):
    result, fresh = named(panel)
    q = past(34, "readers")["readers"]
    for (w, G), H in zip(q["packs"], result):
        G.extend(H)
        assert len({x for p, g in G for x in g[:-1]}) == 16 * len(G)
    old = cover(q)
    for (w, G), H in zip(q["packs"], fresh):
        if len(H) > len(G):
            G[:] = H
    return dict(
        extra=result,
        expanded=old,
        fresh=fresh,
        results=cover(q),
        sizes=[len(G) for w, G in q["packs"]],
    )
