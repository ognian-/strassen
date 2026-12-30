"""All successful adjacent reorderings on each retained 506 word."""

from collections import defaultdict, deque
from functools import cache
from itertools import accumulate, combinations, pairwise

from ..fiftyfour import _signed as s
from ..fiftysix import paidbase as b
from ..fortyseven.common import past


def model(params, w, idx):
    root = b.advance(params[2], 0, frozenset(params[0]), ())
    states = [root]
    masks = [0]
    lookup = {(0, root): 0}
    nexts = [{}]
    prev = [{}]
    potential = deque()

    def take(x, i):
        v = b.take(params[2], x, w[i])
        return v

    def node(m, v):
        if (m, v) not in lookup:
            assert v is not None
            lookup[m, v] = len(states)
            states.append(v)
            masks.append(m)
            nexts.append({})
            prev.append({})
        return lookup[m, v]

    def add(u, i, v):
        if i in nexts[u]:
            assert nexts[u][i] == v
            return
        nexts[u][i] = v
        prev[v][u] = i
        for p, j in prev[u].items():
            if p:
                potential.append((p, j, i, v))
        for j, z in nexts[v].items():
            if u:
                potential.append((u, i, j, z))

    u = 0
    for i in idx:
        v = node(masks[u] | (1 << i), take(states[u], i))
        add(u, i, v)
        u = v
    candidate = given = other = 0
    while potential:
        u, i, j, v = potential.popleft()
        candidate += 1
        if j in nexts[u] and nexts[nexts[u][j]].get(i) == v:
            continue
        next1 = take(states[u], j)
        if next1 is None:
            continue
        next2 = take(next1, i)
        if next2 is None:
            continue
        if next2 != states[v]:
            other += 1
            continue
        given += 1
        t = node(masks[u] | (1 << j), next1)
        add(u, j, t)
        add(t, i, v)
    # Initial calls and all rejoins have disjoint column sets by axis().
    # There is no second opening. Every inventory bound also holds en route.
    assert all(x > 1 and len(h) <= 31 for x, h, d in states[1:])
    sizes = list(accumulate((3 - 2 * n for n, *_ in params[2]), initial=len(params[0])))
    assert max(sizes) == 31 and all(len(h) + len(d) == sizes[x] for x, h, d in states)
    assert other == 0 and len(masks) == len(set(masks))
    assert all(
        len(set(map(s.column, a + b))) == len(a + b)
        for a, b in map(s.sides, params[2] + [q[1:] for q in w])
    )
    n = len(idx)
    order = sorted(range(len(masks)), key=lambda i: masks[i].bit_count())
    counts = [1] + [0] * (len(masks) - 1)
    for u in order:
        for v in nexts[u].values():
            counts[v] += counts[u]
    return (
        {
            "vertices": len(states),
            "edges": sum(map(len, nexts)),
            "two_steps": candidate,
            "squares": given,
            "scripts": counts[n],
        },
        states,
        nexts,
        prev,
        masks,
        order,
    )


def physical(P, w, idx):
    stats, states, nexts, _prev, masks, order = model(P, w, idx)
    mandatory = {j: masks[len(idx)] for j in idx}
    for u, G in enumerate(nexts):
        for i in G:
            mandatory[i] &= masks[u]

    for u, z in enumerate(masks):
        for i, t in mandatory.items():
            assert (z >> i) & 1 or t & ~z or i in nexts[u]
    pos = {s: j for j, s in enumerate(dict.fromkeys(states))}
    q = [pos[s] for s in states]
    alpha = {i: s.axis(*s.label(*w[i][1:])) for i in idx}
    n = len(idx)
    # Minimum remaining visible length with no promise or an open interval.
    future = [{} for _ in order]
    future[n][None] = 0

    def moves(u, i, v):
        # Visible action, then closing or continuing a hidden interval.
        yield None, None, 1
        if u and states[u][0] == states[v][0]:
            for c in range(3):
                if alpha[i] == c:
                    continue
                if v != n:
                    yield (q[v], c), None, 0
                    if q[u] == q[v]:
                        yield None, None, 0
            for a in future[v]:
                if a is None or a[1] == alpha[i]:
                    continue
                yield a, a, 0
                if a[0] == q[u]:
                    yield None, a, 0

    for u in order[-2::-1]:
        A = future[u]
        for i, v in nexts[u].items():
            for a, b0, d in moves(u, i, v):
                if a is None or u:
                    val = d + future[v][b0]
                    A[a] = min(A.get(a, val), val)
    cost = future[0][None]
    queue = [{} for _ in order]
    queue[0][frozenset([None])] = (1, 0, 1, ())
    back = {}
    total = 0
    for i in idx:
        back[i] = total
        total |= 1 << i
    # Determinize the tight transitions only. Multiple tilings of one
    # script must count once. Check whether each prefix ideal has a single
    # viable set of promises.
    valid = set()
    for u in order:
        for i, v in nexts[u].items():
            G = defaultdict(set)
            for a, b0, d in moves(u, i, v):
                if a in future[u] and d + future[v][b0] == future[u][a]:
                    G[a].add(b0)
            inv = (back[i] & ~masks[u]).bit_count()
            for S, (cnt, d, c, p) in queue[u].items():
                T = frozenset(v0 for a in S for v0 in G[a])
                if not T:
                    continue
                valid.add((u, i))
                x, y, z, t = queue[v].get(T, (0, 10**9, 0, ()))
                if d + inv < y:
                    y, z, t = d + inv, 0, p + (i,)
                queue[v][T] = x + cnt, y, z + (c if d + inv == y else 0), t
        assert len(queue[u]) <= 1
    x, y, z, w0 = queue[n][frozenset([None])]
    replay = b.retime(P, [w[i] for i in w0])
    assert not s.ledger(replay)
    best = b.planar(P, replay)
    assert 2 * best["base"] == cost
    stats.update(
        {
            "best": best,
            "count": x,
            "distance": y,
            "nearest": z,
            "word": w0,
            "viable": sum(map(len, queue)),
            "pairs": gaps(idx, order, nexts, masks, valid, mandatory, x),
        }
    )
    return stats


def depths(words, labels, qs):
    bits = {}
    for i, j in qs:
        mask = sum(1 << k for k, w in enumerate(words) if w.index(i) < w.index(j))
        bits.setdefault(mask, (i, j))
    yes = sum(1 << k for k, s in enumerate(labels) if s)

    @cache
    def price(v):
        if not v & yes or v & yes == v:
            return 0, ()
        best = (99, ())
        for m, p in bits.items():
            z = v & m
            if not z or z == v:
                continue
            d, l = price(z)
            if d + 1 >= best[0]:
                continue
            e, r = price(v ^ z)
            if max(d, e) + 1 < best[0]:
                best = (max(d, e) + 1, (p, l, r))
        return best

    res = price((1 << len(words)) - 1)
    price.cache_clear()
    return res


def gaps(idx, order, nexts, masks, valid, mandatory, count):
    # Every sensitive adjacent pair must be asked. All other adjacent
    # swaps leave the answer fixed.
    sensitive = {}
    for u in order:
        for i, v in nexts[u].items():
            if (u, i) not in valid:
                continue
            for j in nexts[v]:
                if (v, j) not in valid or j not in nexts[u]:
                    continue
                if (u, j) not in valid or (nexts[u][j], i) not in valid:
                    sensitive.setdefault((i, j), masks[u])
    pairs = sorted(sensitive)
    chain = sorted(a for a, b0 in pairs if b0 == 649)
    assert len(chain) == 4 and mandatory[654] >> 649 & 1
    assert all(mandatory[j] >> i & 1 for i, j in combinations(chain, 2))
    test = {(a, 649) for a in chain} | {(654, a) for a in chain}
    assert test <= set(pairs)
    direct = sorted(set(pairs) - test)
    guards = defaultdict(set)
    for i, j in direct:
        guards[j].add(i)
    ways = [0] * len(order)
    ways[0] = 1
    for u in order:
        for i, v in nexts[u].items():
            if any(not masks[u] >> j & 1 for j in guards[i]) or (
                i in chain and masks[u] >> 649 & 1 and not masks[u] >> 654 & 1
            ):
                assert (u, i) not in valid
            else:
                ways[v] += ways[u]
    assert ways[len(idx)] == count
    levels = defaultdict(list)
    for u in order:
        levels[masks[u].bit_count()].append(u)
    points = sorted(i for i, row in levels.items() if len(row) == 1)
    panels = []
    for a, z in pairwise(points):
        events = idx[a:z]
        local = [(i, j) for i, j in pairs if i in events]
        assert all(j in events for _, j in local)
        if not local:
            continue
        # Compress orders to the necessary pair readings in just this factor.
        reach = {levels[a][0]: {0: ((), 1, True)}}
        for r in range(a, z):
            for u in levels[r]:
                for i, v in nexts[u].items():
                    L = reach.setdefault(v, {})
                    change = sum(
                        1 << k
                        for k, (x, y) in enumerate(local)
                        if x == i and masks[u] >> y & 1
                    )
                    for w0, (path, h, flag) in reach[u].items():
                        f = flag and (u, i) in valid
                        p, k, t = L.get(w0 | change, (path + (i,), 0, f))
                        assert f == t
                        L[w0 | change] = (p, k + h, t)
        codes = reach[levels[z][0]]
        out = {
            "start": a,
            "end": z,
            "pairs": local,
            "profiles": [[x, n, ok] for x, (_, n, ok) in sorted(codes.items())],
        }
        if len(local) <= 2:
            out.update({"lower": len(local), "upper": len(local)})
        else:
            words, _hist, labels = zip(*codes.values(), strict=True)
            lower = depths(words, labels, combinations(events, 2))[0]
            upper, tree = depths(words, labels, local)
            out.update({"lower": lower, "upper": upper, "tree": tree, "samples": words})
        panels.append(out)
    return {
        "panels": panels,
        "fixed": len(pairs),
        "direct": direct,
        "chain": chain,
        "lower": sum(e["lower"] for e in panels),
        "upper": sum(e["upper"] for e in panels),
        "adjacent": [[p, str(u)] for p, u in sorted(sensitive.items())],
    }


def run(times, inputs):
    P, w, _, _ = b.instance()
    docs = []
    cases = past(57, "scans")["witnesses"]
    for width, idx, z in cases:
        ans = physical(P, w, idx)
        docs.append([width, z["base"], ans])
    control = physical(P, w, sorted(cases[1][1]))
    return {"panels": docs, "control": control}
