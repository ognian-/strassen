"""All shortest routes on the archived compiler endpoints and their legal swaps."""

from collections import Counter, defaultdict
from functools import cache
from itertools import combinations

from ..fiftyfour._excess import Near, corridor, replay
from ..fiftythree._cut import check, preprocess, source, table
from ..fiftythree._swaps import Language
from ..fortyseven.common import past


def dataset():
    K = past(53, "compiler")
    V = past(54, "portcuts")
    S = past(54, "serialcuts")
    for i, (_, _, T, P) in enumerate(source()):
        for j, (p, case, port) in enumerate(zip(P, K[i]["cases"], V[i], strict=True)):
            h = 0 if j == 0 else S[i]["cases"][j - 1]["selected"]
            for extra, n, log, r in port["tests"]:
                _, moves, ledger = r
                start = case["paths"]
                end = []
                for l, X in enumerate(start):
                    Y, costs = replay(T, l, p, case["bills"][l], X, moves[l])
                    assert costs == ledger[l]
                    end.append(Y)
                yield (
                    i,
                    j - 1,
                    T,
                    p,
                    case,
                    h or (1 if h is None else 0),
                    extra,
                    moves,
                    start,
                    end,
                )


def roots(M, X, d):
    v = 1
    for x in X[::-1]:
        v = M.record(((x, v),))
    res = [v]
    for _ in range(d):
        res.append(M.image(res[-1]))
    return res


def between(M, u, v):
    if u == 1:
        yield ()
        return
    V = dict(M.nodes[v])
    for m, w in M.nodes[u]:
        if m not in V:
            continue
        for seq in between(M, w, V[m]):
            yield (m,) + seq


def neighbors(M, X, v, direction):
    memo = {}

    def rec(i, u):
        if i == len(X):
            return True
        key = (i, u)
        if key not in memo:
            memo[key] = any(y == X[i] and rec(i + 1, t) for y, t in M.nodes[u])
        return memo[key]

    u = v
    for i, x in enumerate(X):
        stay = 0
        for y, t in M.nodes[u]:
            if y == x:
                stay = t
                continue
            if (x ^ y).bit_count() != 2:
                continue
            a, b = x & ~y, y & ~x
            Y = list(X)
            for j in range(i, len(X)):
                if j != i:
                    z = X[j]
                    if not z & a or z & b:
                        break
                    y = z ^ a ^ b
                    t = dict(M.nodes[t]).get(y)
                    if t is None:
                        break
                Y[j] = y
                if rec(j + 1, t):
                    if direction:
                        yield (tuple(Y), (i, j, a, b))
                    else:
                        yield (tuple(Y), (i, j, b, a))
        if not stay:
            break
        u = stay


def graph(M, X, Y, d):
    split = d // 2
    P = roots(M, X, split)
    Q = roots(M, Y, d - split)
    # Any shorter path also meets these cones after shrinking one side.
    if d:
        assert next(between(M, P[-1], Q[-2]), None) is None
    mid = set(between(M, P[-1], Q[-1]))
    assert mid
    G = defaultdict(list)
    for U, forward in [(P, False), (Q, True)]:
        levels = mid
        for v in U[-2::-1]:
            stack = set()
            for z in sorted(levels):
                for t, op in neighbors(M, z, v, forward):
                    a, b = (z, t) if forward else (t, z)
                    G[a].append((op, b))
                    stack.add(t)
            levels = stack
        assert levels == {tuple(Y if forward else X)}
    return G


class Lean(Language):
    def __init__(self, M, X, Y):
        self.index = {}
        self.nodes = [(), ()]
        self.sizes = [0, 1]

        @cache
        def permitted(i, v):
            if v <= 1:
                return v
            x, y = X[i], Y[i]
            return self.record(
                tuple(
                    (t, w)
                    for t, z in M.nodes[v]
                    if t & (x & y) == x & y
                    and not t & ~(x | y)
                    and (w := permitted(i + 1, z))
                )
            )

        self.total = permitted(0, M.total)
        self.goal = Y
        v = 1
        for x in X[::-1]:
            v = self.record(((x, v),))
        self.front = [v]

    def row(self):
        @cache
        def merge(V):
            if len(V) == 1:
                return next(iter(V))
            G = defaultdict(set)
            for t in V:
                for x, v in self.nodes[t]:
                    G[x].add(v)
            return self.record(
                tuple((x, merge(frozenset(v))) for x, v in sorted(G.items()))
            )

        @cache
        def step(i, w, z, a, b):
            if w <= 1:
                return w
            G = defaultdict(set)
            for x, u in self.nodes[w]:
                for y, v in self.nodes[z]:
                    if x == y:
                        r = step(i + 1, u, v, -1, -1) if a else step(i + 1, u, v, 0, 0)
                    else:
                        h = x & ~y
                        t = y & ~x
                        if h & self.goal[i] or t & ~self.goal[i]:
                            continue
                        if a and (h != a or t != b):
                            continue
                        if (x ^ y).bit_count() != 2:
                            continue
                        r = step(i + 1, u, v, h, t)
                    if r:
                        G[y].add(r)
            return self.record(
                tuple((x, merge(frozenset(v))) for x, v in sorted(G.items()))
            )

        u = step(0, self.front[-1], self.total, 0, 0)
        if u == self.front[-1]:
            return None
        self.front.append(u)
        for x in self.goal:
            u = dict(self.nodes[u]).get(x)
            if u is None:
                return False
        return True


def joint(graphs, T, p, k, h, start, end):
    root = tuple(map(tuple, start))
    goal = tuple(map(tuple, end))

    @cache
    def cost(l, X):
        return check(T, l, p, X) - k["bills"][l]

    front = [root]
    nodes = {root: 0}
    adj = []
    for z in front:
        edges = {}
        for l, G in enumerate(graphs):
            for move, x in G.get(z[l], ()):
                y = (z[0], x) if l else (x, z[1])
                if cost(0, y[0]) + cost(1, y[1]) > h:
                    continue
                if y not in nodes:
                    nodes[y] = len(front)
                    front.append(y)
                edges[l, *move] = nodes[y]
        adj.append(edges)
    n = nodes[goal]
    ok = {n}
    D = {}
    for i in reversed(range(len(adj))):
        v = {e: j for e, j in adj[i].items() if j in ok}
        if i == n or v:
            D[i] = v
            ok.add(i)
    assert 0 in ok
    return {i: D[i] for i in sorted(ok)}, n


def measure(D, n, start, end):
    pred = defaultdict(list)
    arc = {}
    squares = defaultdict(list)
    for i, M in D.items():
        for e, j in M.items():
            pred[j].append((i, e))
            arc[i, e] = len(arc)
        for e, f in combinations(M, 2):
            a, b = M[e], M[f]
            if f in D[a] and e in D[b]:
                assert D[a][f] == D[b][e]
                squares[D[a][f]].append((i, a, b, e, f))
    B = {}

    def red(v):
        while v and (v.bit_length() in B):
            v ^= B[v.bit_length()]
        return v

    for L in squares.values():
        for i, a, b, e, f in L:
            v = red(
                (1 << arc[i, e])
                ^ (1 << arc[i, f])
                ^ (1 << arc[a, f])
                ^ (1 << arc[b, e])
            )
            if v:
                B[v.bit_length()] = v
    counts = {0: [(1, (), 0, True)]}
    edge = {}

    def final(e):
        l, i, j, a, b = e
        return all(
            start[l][r] & a
            and not end[l][r] & a
            and not start[l][r] & b
            and end[l][r] & b
            for r in range(i, j + 1)
        )

    repeated = False
    for z in D:
        if z == 0:
            continue
        parent = {}

        def find(q, parent=parent):
            while parent[q] != q:
                parent[q] = parent[parent[q]]
                q = parent[q]
            return q

        for i, e in pred[z]:
            for j in range(len(counts[i])):
                parent[i, e, j] = (i, e, j)
        for i, a, b, e, f in squares[z]:
            for r in range(len(counts[i])):
                x = find((a, f, edge[i, e, r]))
                y = find((b, e, edge[i, f, r]))
                parent[x] = y
        tab = {}
        tot = []
        for i, e, j in parent:
            t = tab.setdefault(find((i, e, j)), len(tab))
            edge[i, e, j] = t
            m, labels, charge, clean = counts[i][j]
            repeated |= e in labels
            L = tuple(sorted((*labels, e)))
            v = charge ^ (1 << arc[i, e])
            w = clean and final(e)
            if t == len(tot):
                tot.append((m, L, v, w))
            else:
                q, l, c, a = tot[t]
                assert a == w and l == L and not red(v ^ c)
                tot[t] = (m + q, L, v, w)
        counts[z] = tot
    C = counts[n]
    N = len(C)
    sets = Counter(x[1] for x in C)
    alias = sum(
        not red(v ^ w) for (_, L, v, _), (_, M, w, _) in combinations(C, 2) if L == M
    )
    assert not alias and not repeated
    return [
        len(D),
        len(arc),
        sum(map(len, squares.values())),
        sum(q for q, *_ in C),
        sum(q for q, l, c, w in C if w),
        N,
        len(sets),
        max(sets.values()),
    ], [(L, m) for L, m in sorted(sets.items()) if m > 1]


def frozen(T, p, k, h, start, L, classes):
    # All orderings of these specified operations. Each subset gives
    # a unique schedule if its signed changes can actually be executed.
    n = len(L)
    assert n <= 7 and len(set(L)) == n
    values = {0: tuple(tuple(v) for v in start)}
    fees = {0: 0}
    paths = {0: [((), 0)]}
    for v in range(1, 1 << n):
        for j, (l, a, b, x, y) in enumerate(L):
            e = 1 << j
            if not v & e or v ^ e not in values:
                continue
            base = values[v ^ e]
            old = base[l]
            if any(not old[i] & x or old[i] & y for i in range(a, b + 1)):
                continue
            new = old[:a] + tuple(w ^ x ^ y for w in old[a : b + 1]) + old[b + 1 :]
            state = (base[0], new) if l else (new, base[1])
            assert values.setdefault(v, state) == state
            if v not in fees:
                fees[v] = sum(
                    check(T, i, p, X) - k["bills"][i] for i, X in enumerate(state)
                )
            paths.setdefault(v, []).extend(
                ((*order, j), max(cost, fees[v])) for order, cost in paths[v ^ e]
            )
    full = paths[(1 << n) - 1]
    low = {v for v, r in full if r <= h}
    result = []
    for bound in sorted({h} | {r for v, r in full if r > h}):
        active = {v for v, r in full if r <= bound}
        pending = set(active)
        variable = set()
        partition = []
        while pending:
            root = pending.pop()
            Q = [root]
            for w in Q:
                for i in range(n - 1):
                    q = (*w[:i], w[i + 1], w[i], *w[i + 2 :])
                    if q in active:
                        variable.add(tuple(sorted(w[i : i + 2])))
                    if q in pending:
                        Q.append(q)
                        pending.remove(q)
            if set(Q) & low:
                partition.append(sorted(set(Q) & low))
        reps = sorted(t[0] for t in partition)
        if bound == h:
            assert len(reps) == classes
            stable = [
                (i, j) for i, j in combinations(range(n), 2) if (i, j) not in variable
            ]
            distinct = len(
                {tuple(w.index(i) < w.index(j) for i, j in stable) for w in reps}
            )
            first = reps
        result.append([bound, len(active), len(reps)])
        if len(reps) == 1:
            break
    return {
        "moves": [
            [l, a, b, x.bit_length() - 1, y.bit_length() - 1] for l, a, b, x, y in L
        ],
        "representatives": first,
        "orders": distinct,
        "prices": result,
    }


def direct(M, X, Y):
    V = Lean(M, X, Y)
    found = False
    while found is False:
        found = V.row()
    return len(V.front) - 1 if found else None


def run(times, inputs):
    result = []
    previous = None
    for i, j, T, p, case, h, ex, moves, start, end in dataset():
        if i != previous:
            data = [preprocess(table(T, l)) for l in range(2)]
            previous = i
        graphs = []
        models = []
        for l, (X, Y, m) in enumerate(zip(start, end, moves, strict=True)):
            if not m:
                assert X == Y
                graphs.append({})
                models.append(None)
                continue
            M = Near(corridor(data[l], p, h))
            graphs.append(graph(M, X, Y, len(m)))
            models.append(M)
        D, n = joint(graphs, T, p, case, h, start, end)
        counts, multiple = measure(D, n, start, end)
        d = sum(map(len, moves))
        cap = d
        if not counts[4]:
            ds = [
                direct(M, X, Y) if M else 0
                for M, X, Y in zip(models, start, end, strict=True)
            ]
            cap = None if None in ds else sum(ds)
            assert cap is None or cap > d
        splits = [frozen(T, p, case, h, start, L, m) for L, m in multiple]
        result.append(
            {
                "id": [i, j, ex],
                "reserve": h,
                "distance": d,
                "direct": cap,
                "counts": counts,
                "splits": splits,
            }
        )
    return {
        "cases": result,
        "totals": [sum(v["counts"][i] for v in result) for i in range(7)],
    }
