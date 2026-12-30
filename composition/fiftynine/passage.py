"""Which successful intermediates of 539 are actually indispensable?"""

from collections import Counter, defaultdict
from functools import cache
from heapq import heappop, heappush
from itertools import pairwise

from ..fiftyeight.choicesgates import neighbors
from ..fiftysix import thirdloan as t


def rates():
    for key, k, j, h, d, g, params in t.cases():
        if key == 539:
            _, legal, _ = t.walks(k, h, d, g, params, True)
            assert len(legal) == 176
            return {
                date: {
                    w: sum(p[date][-1].count(q) for q in (2873145, 2868793))
                    for w, p in sorted(legal.items())
                }
                for date in (2, 4)
            }
    raise AssertionError


def transfer(r, A, B, peak, width, forbid=()):
    """Minimum failed visits then swaps. Count marked schedules at that minimum."""
    reach = {}
    pre = defaultdict(list)
    work = [(0, 0, (w, 0)) for w in sorted(A)]
    reach.update((v, (n, d)) for n, d, v in work)
    end = None
    final = []
    while work:
        n, d, u = heappop(work)
        if reach.get(u) != (n, d):
            continue
        if end and (n, d) > end:
            break
        x, h = u
        if x in B:
            final.append(u)
            end = n, d
            continue
        for y in neighbors(x):
            if y not in r or y in forbid or r[y] > peak:
                continue
            bad = bool(r[y])
            run = h + 1 if bad else 0
            if run > width:
                continue
            v = y, run if width < len(r) else 0
            candidate = n + bad, d + 1
            prev = reach.get(v)
            if prev is None or prev > candidate:
                reach[v] = candidate
                pre[v] = []
                heappush(work, (*candidate, v))
            if reach[v] == candidate:
                pre[v].append(u)
    if not end:
        return None

    @cache
    def support(v):
        w, _h = v
        hit = frozenset({w} if not r[w] and w not in A and w not in B else {})
        if not pre[v]:
            return {hit: (1, [w])}
        data = {}
        for u in pre[v]:
            for S, (mult, sample) in support(u).items():
                n, p = data.get(S | hit, (0, [*sample, w]))
                data[S | hit] = n + mult, p
        return data

    data = {}
    for v in final:
        for S, (mult, sample) in support(v).items():
            n, p = data.get(S, (0, sample))
            data[S] = n + mult, p
    support.cache_clear()
    return {
        "visits": end[0],
        "swaps": end[1],
        "count": sum(n for n, p in data.values()),
        "uses": [
            [sorted(h), n, p]
            for h, (n, p) in sorted(
                data.items(), key=lambda i: (len(i[0]), sorted(i[0]))
            )
        ],
    }


def projected(r, peak, width):
    # Contract only stretches of failures, from each good vertex.
    weights = {}
    for root in sorted(k for k in r if r[k] == 0):
        pool = [[root]]
        seen = {root}
        friends = {}
        for path in pool:
            for v in neighbors(path[-1]):
                if v not in r or v in seen or r[v] > peak:
                    continue
                seen.add(v)
                if r[v] == 0:
                    friends[v] = path + [v]
                elif len(path) <= width:
                    pool.append(path + [v])
        weights[root] = friends
    return weights


def cut(G, A, B):
    # Flow on successful vertices. Split central addresses, keep endpoints free.
    W = defaultdict(Counter)
    L = len(G) + 1
    src = (-1, 0)
    dest = (-1, 1)
    for u in G:
        W[u, 0][u, 1] = L if u in A | B else 1
        if u in A:
            W[src][u, 0] = L
        if u in B:
            W[u, 1][dest] = L
        for v in G[u]:
            W[u, 1][v, 0] = L
    F = defaultdict(Counter)

    def walk(X):
        prev = {src: None}
        todo = [src]
        for x in todo:
            for v, n in X[x].items():
                if n > 0 and v not in prev:
                    prev[v] = x
                    todo.append(v)
        return prev

    residual = defaultdict(Counter)
    for x, row in W.items():
        residual[x].update(row)
    for f in range(L):
        prev = walk(residual)
        if dest not in prev:
            break
        v = dest
        while v != src:
            u = prev[v]
            residual[u][v] -= 1
            residual[v][u] += 1
            F[u][v] += 1
            F[v][u] -= 1
            v = u
    else:
        return None
    blocked = sorted(v for v in G if (v, 0) in prev and (v, 1) not in prev)
    assert len(blocked) == f
    paths = []
    for _ in range(f):
        prev = walk(F)
        v = dest
        nodes = []
        while v != src:
            u = prev[v]
            if u != src and u[1] == 0:
                nodes.append(u[0])
            F[u][v] -= 1
            v = u
        nodes.reverse()
        word = [nodes[0]]
        for x, y in pairwise(nodes):
            word.extend(G[x][y][1:])
        paths.append(word)
    return blocked, paths


def clients(r, date):
    groups = t.classes([v for v in r if not r[v]])
    return (groups[0], groups[1]) if date == 2 else ({"AaBbDCcd"}, {"BbAaDCcd"})


def common(ledger, policy, forbid):
    # All shortest simultaneous passages under both clocks.
    p, q = ledger.values()
    src = "AaBbDCcd"
    dest = "BbAaDCcd"
    root = (src, 0, 0)
    d = {root: (0, 0)}
    pre = defaultdict(list)
    work = [(0, 0, root)]
    goal = dest, 0, 0
    while work:
        cost, n, k = heappop(work)
        if (cost, n) != d[k]:
            continue
        if k == goal:
            break
        u, i, j = k
        for v in neighbors(u):
            if v not in p or v in forbid:
                continue
            a, b0 = p[v] > 0, q[v] > 0
            x, y = (i + 1) * a, (j + 1) * b0
            if policy == "merge":
                x, y = (i + 1) * (a or b0), 0
                if x > 3:
                    continue
            elif policy:
                if x > policy[0] or y > policy[1]:
                    continue
            else:
                x, y = 0, 0
            h = v, x, y
            z = cost + a + b0, n + 1
            if h not in d or z < d[h]:
                d[h] = z
                heappush(work, (*z, h))
                pre[h] = []
            if d[h] == z:
                pre[h].append(k)
    if goal not in d:
        return None, []

    def paths(end):
        if end == root:
            yield (src,)
        else:
            for node in pre[end]:
                for path in paths(node):
                    yield path + (end[0],)

    return d[goal], sorted(paths(goal))


def cover(banks):
    # Distinct cheapest whole routes on a disclosed one-address outage.
    all_paths = sorted(set.union(*banks))
    tags = {}
    for x in all_paths:
        u = sum(1 << j for j, T in enumerate(banks) if x in T)
        tags.setdefault(u, x)
    columns = [k for k in tags if not any(k != l and k & ~l == 0 for l in tags)]

    def f(mask):
        if mask == 0:
            return ()
        i = min(
            (i for i in range(len(banks)) if mask >> i & 1),
            key=lambda j: sum(u >> j & 1 for u in columns),
        )
        return min(((tags[u], *g(mask & ~u)) for u in columns if u >> i & 1), key=len)

    g = cache(f)
    result = g((1 << len(banks)) - 1)
    g.cache_clear()
    return result


def joint(data, policy):
    p, q = data.values()
    addresses = {k for k in p if (not q[k] or (not p[k] and k.startswith("DC")))} - {
        "AaBbDCcd",
        "BbAaDCcd",
    }
    best, paths = common(data, policy, ())
    assert paths
    U = set().union(*paths) & addresses
    I = set.intersection(*map(set, paths)) & addresses
    usable = [set(paths)]
    codes = [["", best, len(paths)]]
    for v in sorted(U):
        if v in I:
            score, orders = common(data, policy, {v})
        else:
            score, orders = best, [z for z in paths if v not in z]
        codes.append([v, score, len(orders)])
        if orders:
            usable.append(set(orders))
    common_prefixes = [()]
    plans = []
    for h in range(1, len(paths[0]) + 1):
        possible = set.intersection(*({z[:h] for z in B} for B in usable))
        if not possible:
            break
        common_prefixes = sorted(possible)
    prefix = common_prefixes[0]
    for n in (1, len(prefix)):
        plans.append(cover([{z for z in B if z[:n] == prefix[:n]} for B in usable]))
    horizon = max(len(z) for B in usable for z in B)
    minima = [
        len(cover([{z[:n] for z in B} for B in usable])) for n in range(1, horizon + 1)
    ]
    costs = [len({z[:n] for z in plans[1]}) for n in range(1, horizon + 1)]
    selected, profile = nest(usable, horizon)
    lower = [
        private([{z[:n] for z in B} for B in usable], k)
        for n, k in enumerate(minima, 1)
    ]
    assert profile == minima and all(lower)
    step = minima.index(2)
    exception = next(x for x in lower[step] if x)
    uncommon = {z[: step + 1] for z in usable[exception]}
    cuts = []
    for h, block in enumerate(lower):
        if not h or minima[h] == minima[h - 1]:
            continue
        assert exception in block
        for j in block:
            assert all(
                (z[: step + 1] in uncommon) == (j == exception) for z in usable[j]
            )
        assert (
            sum(z[: step + 1] in uncommon for z in {w[: h + 1] for w in selected}) == 1
        )
        cuts.append([h, block])
    banned, orders = common(data, policy, U)
    return {
        "limit": policy,
        "addresses": len(addresses),
        "clean": paths,
        "cases": codes,
        "minima": minima,
        "calendar": costs,
        "common": sorted(I),
        "witnesses": cuts,
        "exception": exception,
        "rare": sorted(uncommon),
        "nested": selected,
        "profile": profile,
        "cliques": lower,
        "prefix": prefix,
        "plans": plans,
        "delete_all": [banned, len(orders), orders[:1]],
    }


def run(times, inputs):
    z = rates()
    docs = []
    for date, r in z.items():
        A, B = clients(r, date)
        peak = date // 2
        assert transfer(r, A, B, peak, 2) is None
        assert transfer(r, A, B, peak - 1, 176) is None
        clean = transfer(r, A, B, peak, 3)
        pool = set.union(*(set(h) for h, n, p in clean["uses"]))
        hard = set.intersection(*(set(h) for h, n, p in clean["uses"]))
        cuts = []
        for width in (3, 4, 5, 6, 7, 176):
            G = projected(r, peak, width)
            blocked, disjoint = cut(G, A, B)
            assert transfer(r, A, B, peak, width, blocked) is None
            cuts.append([width, blocked, disjoint])
        losses = []
        for width in (3, 176):
            for D in (set(), hard, pool):
                losses.append([width, sorted(D), transfer(r, A, B, peak, width, D)])
        docs.append(
            {
                "date": date,
                "groups": [sorted(A), sorted(B)],
                "hard": sorted(hard),
                "cuts": cuts,
                "losses": losses,
            }
        )
    return {
        "costs": [[k, x, z[4][k]] for k, x in z[2].items()],
        "clients": docs,
        "joint": [
            joint(z, i) for i in ((3, 3), (3, 4), (4, 3), (4, 4), (5, 5), None, "merge")
        ],
    }


def nest(banks, n):
    return tables(tuple(map(frozenset, banks)), n)


@cache
def tables(banks, n):
    tags = {
        x: sum(1 << j for j, T in enumerate(banks) if x in T)
        for x in sorted(frozenset.union(*banks))
    }

    def solve(paths, depth):
        if depth == n:
            (x,) = paths
            return {tags[x]: (1, (x,))}
        pool = defaultdict(list)
        for path in paths:
            pool[path[: depth + 1]].append(path)
        acc = {0: (0, ())}
        for L in pool.values():
            group = solve(L, depth + 1)
            upd = {} if any(T <= set(L) for T in banks) else acc.copy()
            for u, (c, v) in acc.items():
                for h, (k, p) in group.items():
                    if u | h not in upd or upd[u | h][0] > c + k:
                        upd[u | h] = (c + k, v + p)
            acc = upd
        # If every realization of a demand starts in this subtree, a
        # complete cover that enters it must have satisfied the demand.
        region = set(paths)
        must = sum(1 << j for j, T in enumerate(banks) if T <= region)
        return {k: (c + 1, p) for k, (c, p) in acc.items() if k and not must & ~k}

    price, routes = solve(list(tags), 1)[(1 << len(banks)) - 1]
    profile = [len({z[:d] for z in routes}) for d in range(1, n + 1)]
    assert sum(profile) == price
    return routes, profile


def private(banks, k):
    def clique(L, n):
        if not n:
            return []
        for i, j in enumerate(L):
            if len(L) - i < n:
                break
            ans = clique(
                [x for x in L[i + 1 :] if banks[x].isdisjoint(banks[j])], n - 1
            )
            if ans is not None:
                return [j, *ans]
        return None

    return clique(list(range(len(banks))), k)
