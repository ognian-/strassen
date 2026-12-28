"""Simultaneous interval scripts on the program-7 draw requiring reserve three."""

from collections import defaultdict
from functools import cache

from ..fiftyfour._excess import Near, closed, corridor, replay
from ..fiftythree._cut import layers, preprocess, source, table
from ..fortyseven.common import past
from .maskprice import exact, nested, word


def unions(M):
    @cache
    def merge(keys):
        if not keys:
            return 0
        if len(keys) == 1:
            return next(iter(keys))
        nodes = defaultdict(set)
        for t in keys:
            for x, v in M.nodes[t]:
                nodes[x].add(v)
        return M.record(
            tuple((x, merge(frozenset(v))) for x, v in sorted(nodes.items()))
        )

    return merge


def bridge(M, targets):
    """Both radius-two balls, then only possible geodesic levels."""
    levels = []
    for q in targets:
        a = M.image(q)
        levels.append([q, a, M.image(a)])
    left, right = levels
    assert not exact(M, left[1], right[2], False)
    mid = exact(M, left[2], right[2], False)
    assert mid
    ends = []
    for q, a, _ in levels:
        x = exact(M, a, M.image(mid), False)
        ends.append([exact(M, q, M.image(x), False), x])
    return [*ends[0], mid, *ends[1][::-1]]


def changes(x, y, u):
    if x == y:
        return -1 if u else 0
    if u == 0 and (x ^ y).bit_count() == 2 or u == (x & ~y, y & ~x):
        return (x & ~y, y & ~x)
    return None


def analyze(S, a, Q, b, l):
    """Project complete witnessing scripts onto the two initial schedules."""
    M = Near((1, []))
    merge = unions(M)

    def nexts(roots, modes, x):
        if not modes:
            yield x, (), ()
            return
        for y, v in S.nodes[roots[0]]:
            w = changes(x, y, modes[0])
            if w is None:
                continue
            for z, vs, ws in nexts(roots[1:], modes[1:], y):
                yield z, (v, *vs), (w, *ws)

    @cache
    def rec(g, j, modes):
        if j == 1:
            return int(all(modes))
        row = defaultdict(set)
        for x, u in S.nodes[g[0]]:
            for z, vs, ws in nexts(g[1:], modes, x):
                for y, v in Q.nodes[j]:
                    if z & ~y if l else y & ~z:
                        continue
                    if val := rec((u, *vs), v, ws):
                        row[(x, y) if not l else (y, x)].add(val)
        return M.record(tuple((x, merge(frozenset(v))) for x, v in sorted(row.items())))

    T = rec(tuple(a), b, (0,) * (len(a) - 1))
    rec.cache_clear()
    merge.cache_clear()
    return M, T


def spread(M, u, graphs):
    """Prepend one optimal edit to either schedule in the pair language."""
    merge = unions(M)

    @cache
    def step(v, side, t, mode):
        if v == 1:
            return 1
        H = defaultdict(set)
        for pair, w in M.nodes[v]:
            for y, q in graphs[side][0].nodes[t]:
                z = changes(pair[side], y, mode)
                if z is None:
                    continue
                a = step(w, side, q, z)
                if a:
                    key = (pair[0], y) if side else (y, pair[1])
                    H[key].add(a)
        return M.record(tuple((x, merge(frozenset(V))) for x, V in sorted(H.items())))

    root = merge(frozenset(step(u, l, q, 0) for l, (_, q) in enumerate(graphs)))
    step.cache_clear()
    merge.cache_clear()
    return root


def prepare(S, p):
    classes = past(53, "openings")[2]["cases"][0]
    thresholds = past(54, "serialcuts")[2]["cases"][0]
    data = []
    for j in [0, 1]:
        t = preprocess(table(S, j))
        G = Near(corridor(t, p, 3))
        price, H = layers(t, p)
        roots = [G.conv(m) for m in closed(H, classes["sides"][j])]
        merge = unions(G)
        split = thresholds["sides"][j]["groups"][2]
        assert split == ([0, 1] if j else [0, 0, 0, 3, 3])
        U = [
            merge(frozenset(r for q, r in zip(split, roots, strict=True) if q == v))
            for v in sorted(set(split))
        ]
        merge.cache_clear()
        data.append((G, bridge(G, U), U, roots, price))
    (A, _, x, _, _), (B, _, y, _, _) = data
    assert not any(nested(A, B, x[i], y[1 - i]) for i in [0, 1])
    return data


def distance(M, a, b):
    # Variation of a finite label-membership vector along the time axis.
    # This is separate from edit distance.
    return ((M ^ a) & ~b).bit_count()


def lower(data, start):
    """One edit changes the first differences of the masks in four units."""
    (A, _, aa, _, _), (B, _, bb, _, _) = data
    X, Y = zip(*start, strict=True)

    def jump(a, b, c, d):
        return (
            distance(a, b, c ^ d)
            + distance(c, d, a ^ b)
            + 2 * ((a ^ b) & (c ^ d) & (a ^ c)).bit_count()
        )

    @cache
    def rec(i, u, v, s, t):
        if u == 1:
            return 0
        ans = 10**6
        for x, k in A.nodes[u]:
            for y, h in B.nodes[v]:
                if y & ~x:
                    continue
                a = jump(x, s, X[i], X[i - 1] if i else 0)
                b = jump(y, t, Y[i], Y[i - 1] if i else 0)
                ans = min(ans, a + b + rec(i + 1, k, h, x, y))
        return ans

    out = [rec(0, a, b, 0, 0) for a, b in zip(aa, bb, strict=True)]
    rec.cache_clear()
    return out


def price(data, i):
    records = []
    for l in [0, 1]:
        S, a, _, _, _ = data[l]
        Q, _, r, _, _ = data[1 - l]
        records.append(analyze(S, a[::-1] if i ^ l else a, Q, r[1 ^ i ^ l], l))
    (N, v), (M, T) = records
    N.front = [v]
    counts = [N.sizes[v], M.sizes[T], M.sizes[exact(M, T, M.conv(N), False)]]
    assert counts[0] == counts[2]
    graphs = [(A, q[i ^ l]) for l, (A, _, q, _, _) in enumerate(data)]
    (A, x), (B, y) = graphs
    n = A.sizes[x] * B.sizes[y]
    history = [T]
    while M.sizes[history[-1]] != n:
        z = spread(M, history[-1], graphs)
        assert M.sizes[z] > M.sizes[history[-1]]
        history.append(z)
    diff = exact(M, history[-1], history[-2], True)
    hard = word(M, diff, 0)
    return {
        "size": n,
        "change_12_13_both": counts,
        "prep": [M.sizes[z] for z in history],
        "example": word(M, T, 0),
        "last": hard,
        "variation": lower(data, hard),
    }


def witness(S, p, data, row, i):
    # Extract the four replacements by intersecting with each successive level.
    B, W, _, _, price = data[1]
    X, Y = zip(*row["example"], strict=True)
    levels = W if i else W[::-1]
    v = 1
    for z in reversed(Y):
        v = B.record(((z, v),))
    B.front = [v]
    for q in levels[1:]:
        B.front.append(exact(B, B.image(B.front[-1]), q, False))

    @cache
    def choose(j, u):
        if u == 1:
            return ()
        for y, v in B.nodes[u]:
            if y & ~X[j]:
                continue
            if (t := choose(j + 1, v)) is not None:
                return (y, *t)
        return None

    goal = choose(0, B.front[-1])
    steps = B.trail(4, goal)
    final, fees = replay(S, 1, p, price, Y, steps)
    assert tuple(final) == goal and max(fees) == 3 and fees[-1] == 0
    return steps, fees


def run(times, inputs):
    S, P = list(source())[2][2:]
    p = P[1]
    data = prepare(S, p)
    rows = []
    for i in range(2):
        r = price(data, i)
        r["replay"] = witness(S, p, data, r, i)
        rows.append(r)
    return {
        "graphs": [[M.sizes[M.total], [M.sizes[x] for x in W]] for M, W, *_ in data],
        "groups": rows,
    }
