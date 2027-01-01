"""Common maps and paths at the first larger uniform fork."""

from functools import cache
from itertools import combinations, permutations

from ..fortyseven.common import past
from ..sixty.choicesbase import emit
from ..sixty.choicesboxes import bits


def sort0(order, p):
    x = list(p)
    for i in order:
        if x[i] < x[0]:
            x[0], x[i] = x[i], x[0]
    return tuple(x)


def fork(n):
    P = list(permutations(range(n)))
    names = {p: i for i, p in enumerate(P)}
    good = sum(1 << j for j, p in enumerate(P) if not p[0])
    windows = [
        (u, v, d) for u, v in combinations(range(n), 2) for d in range(1, v - u + 1)
    ]

    def step(p, q, w):
        u, v, d = w
        return all(
            x == y or (abs(x - y) <= d and u <= min(x, y) <= max(x, y) <= v)
            for x, y in zip(p, q, strict=True)
        )

    adj = [
        [sum(1 << i for i, q in enumerate(P) if step(p, q, w)) for p in P]
        for w in windows
    ]
    maps = [[names[sort0(order, p)] for p in P] for order in permutations(range(1, n))]
    assert len(set(map(tuple, maps))) == len(maps)
    for m in maps:
        assert all(m[i] == i for i in bits(good))
        assert all(
            r[m[i]] >> m[j] & 1 for r in adj for i in range(len(P)) for j in bits(r[i])
        )
    return P, good, windows, adj, maps


def close(F, moves):
    """moves(y) returns pairs (label, allowed legal assignments) at unrestricted y."""
    _P, good, _W, A, _maps = F

    @cache
    def advance(i, z):
        view = 0
        for x in bits(z):
            view |= A[i][x]
        return view & good

    queue = [(i, 1 << i) for i in bits(good)]
    trace = {t: None for t in queue}
    for v in queue:
        x, R = v
        for k, r in enumerate(A):
            G = advance(k, R)
            for y in bits(r[x]):
                if good >> y & 1 and not (G >> y & 1):
                    walk = [[k, y, G, None]]
                    while trace[v] is not None:
                        a, b, m = trace[v]
                        walk.append([b, v[0], v[1], m])
                        v = a
                    walk.append([None, *v, None])
                    return len(trace), walk[::-1]
                for mark, M in moves[y]:
                    t = (y, G & M)
                    if t not in trace:
                        queue.append(t)
                        trace[t] = (v, k, mark)
    return len(trace), []


def separate(F, subset):
    P, _good, _W, _A, maps = F
    # Relax any alphabet with protected maps outside one forbidden order by
    # letting an adversary redesign the bill freshly at every destination.
    moves = [
        [
            (i, sum(1 << j for j in {maps[q][y] for q in subset if q != i}))
            for i in subset
        ]
        for y in range(len(P))
    ]
    return close(F, moves)


def construction(F):
    P, good, W, A, maps = F
    orders = list(permutations(range(1, len(P[0]))))
    masks = [None] * len(orders)
    # Each bill freezes a descending chain, permitting every other order.
    Y = []
    for i, order in enumerate(orders):
        p = [len(order)] + [order[::-1].index(j) for j in range(1, len(order) + 1)]
        x = P.index(tuple(p))
        Y.append(x)
        masks[i] = sum(1 << j for j in {g[x] for z, g in enumerate(maps) if z != i}) | (
            1 << x
        )
        assert not masks[i] >> maps[i][x] & 1
        assert all(masks[i] >> g[x] & 1 for z, g in enumerate(maps) if z != i)
    # Use a full window up to but excluding the already agreed prefix.
    paper = []
    R = 1
    x = 0
    for i, (sigma, y) in enumerate(zip(orders, Y, strict=True)):
        k = 0
        if i:
            while orders[i - 1][k] == sigma[k]:
                k += 1
        top = len(sigma) if not i else len(sigma) - 1 - k
        t = W.index((0, top, top))
        assert A[t][x] >> y & 1
        R = masks[i] & good & sum(1 << u for u in bits(good) if A[t][u] & R)
        paper.append([t, y, i, R])
        x = y
    assert not R
    t = W.index((0, len(sigma), len(sigma)))
    assert A[t][x] & 1
    paper.append([t, 0, None, 0])
    return {"masks": masks, "paper": paper}


def independent(F):
    P, good, _W, _A, maps = F
    # Legal cut 38. Admit three illegal alternatives.
    B = 38 | sum(1 << k for k in (12, 13, 16))

    def moves(bills):
        return [
            [(None, good)] + [(m, m & good) for m in bills if m >> x & 1]
            for x in range(len(P))
        ]

    lost = [next(x for x in bits(B) if not B >> g[x] & 1) for g in maps]
    count, path = close(F, moves([B]))
    assert count == 390
    assert not path
    trials = []
    for y in range(6, len(P)):
        for i in sorted({m[y] for m in maps}):
            other = (1 << y) | (1 << i)
            t, p = close(F, moves([B, other]))
            trials.append([y, i, t, p])
    return {"bill": B, "blocks": lost, "closures": count, "tests": trials}


def replay539():
    from ..fiftynine import passage

    costs = passage.rates()[2]
    A, B = passage.clients(costs, 2)
    _, J, old = past(60, "choicescompiler")["stock"]
    quotes = []
    for mask in range(4):
        r = passage.transfer(costs, A, B, 1, 3, [J[i] for i in bits(mask)])
        assert all(r[k] == old[mask][k] for k in ("visits", "swaps", "count"))
        quotes.append(r)
    # All optimal paths. Edges between time layers come with genuine swaps.
    front = [(x, 0, 0) for x in sorted(A)]
    paths = {(x, 0, 0): [(x,)] for x in A}
    reached = set(front)
    for t in range(12):
        nextp = {}
        for x, i, b in front:
            for y in sorted(passage.neighbors(x)):
                if y not in costs or costs[y] > 1:
                    continue
                j = (i + 1) * costs[y]
                d = b + costs[y]
                if j <= 3 and d <= 6 and (y, j, d) not in reached:
                    nextp.setdefault((y, j, d), []).extend(
                        (*s, y) for s in paths[x, i, b]
                    )
        # Drop all strings with the same last state except those achieving
        # the least length to that state. Ties are all needed.
        reached.update(nextp)
        paths = nextp
        front = sorted(nextp)
    words = sorted(s for (y, j, d), w in paths.items() if y in B and d == 6 for s in w)
    assert len(words) == 8
    split = [[s for s in words if z not in s] for z in J]
    assert len(split[0]) == len(split[1]) == 4
    common = [
        len({s[: i + 1] for s in split[0]} & {s[: i + 1] for s in split[1]})
        for i in range(13)
    ]
    return {"deletions": J, "bills": quotes, "words": words, "common": common}


def run():
    data = []
    for n in (3, 4, 5):
        F = fork(n)
        d = construction(F)
        d["windows"] = F[2]
        d["assignments"] = F[0]
        if n == 4:
            d["orders"] = [
                [sub, *separate(F, sub)]
                for k in range(2, 7)
                for sub in combinations(range(6), k)
            ]
            d["paths_without_map"] = independent(F)
        data.append(d)
    return {"forks": data, "returned": replay539()}


if __name__ == "__main__":
    emit(run)
