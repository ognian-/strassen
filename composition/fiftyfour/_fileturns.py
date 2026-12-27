"""Sharp prices of inherited turns under fixed directed counts and endpoints."""

from collections import Counter, defaultdict
from functools import cache
from itertools import combinations, groupby, pairwise

from ..liv_pilot.bytebook import P
from ..liv_pilot.frames import G, L, change

NAME = {p: j for j, p in enumerate(P[:9], 1)}


def runs(data):
    return [v for v, _ in groupby(data)]


@cache
def delta(a, b, c):
    """Square minus line hits at changes of run. Skip triples with unknown names."""
    if a not in NAME or b not in NAME or c not in NAME:
        return 0
    return int(change(G, (NAME[a], 0), NAME[b])[1] == NAME[c]) - int(
        change(L, (NAME[a], 0), NAME[b])[1] == NAME[c]
    )


def score(data):
    seq = runs(data)
    return sum(map(delta, seq, seq[1:], seq[2:]))


def paths(roots, costs, flow):
    # Shortest residual paths. Forward arcs have unlimited capacity.
    dist = dict.fromkeys(roots, 0)
    pred = {}
    edges = [(a, b, w) for (a, b), w in costs.items()]
    edges.extend((b, a, -w) for (a, b), w in costs.items() if flow[a, b])
    for _ in range(len({a for a, _, _ in edges} | {b for _, b, _ in edges})):
        changed = False
        for a, b, w in edges:
            if a in dist and (b not in dist or dist[b] > dist[a] + w):
                dist[b] = dist[a] + w
                pred[b] = a
                changed = True
        if not changed:
            return dist, pred
    raise AssertionError("negative residual cycle")


def solve(mu, b, z):
    supply = {(0, a): v for (a, r), v in sorted(mu.items()) if r == b}
    demand = {(1, c): v for (r, c), v in sorted(mu.items()) if r == b}
    costs = {(l, r): z * delta(l[1], b, r[1]) for l in supply for r in demand}
    flow = Counter()
    while any(supply.values()):
        dist, pred = paths([a for a in supply if supply[a]], costs, flow)
        tail = min((c for c in demand if demand[c]), key=dist.get)
        step = demand[tail]
        v = tail
        path = []
        while v in pred:
            u = pred[v]
            if v[0]:
                path.append((u, v, 1))
            else:
                step = min(step, flow[v, u])
                path.append((v, u, -1))
            v = u
        step = min(step, supply[v])
        if step <= 0:
            raise AssertionError("zero augmentation")
        for a, c, sign in path:
            flow[a, c] += step * sign
        supply[v] -= step
        demand[tail] -= step
    # A directly checkable dual lower bound, even without the augmentations.
    p, _ = paths([*supply, *demand], costs, flow)
    dual = sum(mu[b, c] * p[1, c] for _, c in demand) - sum(
        mu[a, b] * p[0, a] for _, a in supply
    )
    if any(p[c] - p[a] > w for (a, c), w in costs.items()):
        raise AssertionError("dual violation")
    if dual != sum(n * costs[k] for k, n in flow.items()):
        raise AssertionError("duality gap")
    return Counter({(a, b, c): v for ((_, a), (_, c)), v in flow.items() if v})


def components(turns):
    g = defaultdict(set)
    for (a, b, c), n in turns.items():
        if n:
            g[a, b].add((b, c))
            g[b, c].add((a, b))
    index = {}
    for p in g:
        if p in index:
            continue
        queue = [p]
        while queue:
            v = queue.pop()
            if v in index:
                continue
            index[v] = p
            queue.extend(g[v])
    return index


def splice(turns):
    count = 0
    while True:
        ix = components(turns)
        if len(set(ix.values())) == 1:
            return count
        for l, r in combinations(sorted(+turns), 2):
            a, b, c = l
            u, v, w = r
            if (
                b == v
                and ix[a, b] != ix[u, v]
                and delta(a, b, w) + delta(u, b, c) == delta(*l) + delta(*r)
            ):
                turns[l] -= 1
                turns[r] -= 1
                turns[a, b, w] += 1
                turns[u, b, c] += 1
                count += 1
                break
        else:
            raise ValueError("no zero-price splice found")


def extremum(data, z):
    """Return a trail attaining the local sum bound, or stop if splicing fails."""
    seq = runs(data)
    mu = Counter(pairwise([-1, *seq, -1]))
    turns = Counter()
    for b in sorted(set(seq)):
        turns.update(solve(mu, b, z))
    optimum = sum(n * delta(*k) for k, n in turns.items())
    swaps = splice(turns)
    moves = defaultdict(list)
    for (a, b, c), n in sorted(turns.items()):
        moves[a, b].extend([(b, c)] * n)
    stack = [(-1, seq[0])]
    path = []
    while stack:
        nxt = moves[stack[-1]]
        if nxt:
            stack.append(nxt.pop())
        else:
            path.append(stack.pop())
    if Counter(path) != mu:
        raise AssertionError("edge inventory")
    loops = Counter(a for a, b in pairwise(data) if a == b)
    out = bytearray()
    for _, b in reversed(path[1:]):
        out.extend([b] * (1 + loops.pop(b, 0)))
    if (
        out[0] != data[0]
        or out[-1] != data[-1]
        or Counter(pairwise(out)) != Counter(pairwise(data))
    ):
        raise AssertionError("wrong trail")
    if score(out) != optimum:
        raise AssertionError("bound unattained")
    return optimum, swaps, bytes(out)
