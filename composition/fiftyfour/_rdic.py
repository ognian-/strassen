"""Recompile only the descendants of a changed RDIC address."""

from collections import Counter, defaultdict
from functools import cache
from itertools import combinations
from time import perf_counter

from ..thirtyone.rdic import engine, reach, solve


def packed(groups, colors):
    result = [[0] * 4 for _ in range(max(colors.values()) + 1)]
    for i, c in colors.items():
        for j, b in enumerate(groups[i]):
            result[c][j] |= b
    return tuple(tuple(b) for b in result)


def counts(blocks):
    return tuple(
        sum((x[k] & y[k]).bit_count() for x, y in combinations(blocks, 2))
        for k in range(4)
    )


def improve(g, adj, first):
    # Same strict-improvement rule and insertion order as XLV. On an
    # optimal initial colouring preserve it, including its traversal order.
    labels = range(1 + max(first.values()))
    v = [sum(b << (66 * j) for j, b in enumerate(x)) for x in g]
    top = sum(counts(packed(g, first)))
    pick = first
    part = {}
    b = [0] * len(labels)

    # Each bit common to a conflicting pair must occur in >=2 colours.
    # A common triangle forces >=3. Count already paid pairs only once.
    forced = triple = 0
    if not top:
        return pick
    for i, ns in enumerate(adj):
        for j in ns:
            if j < i or not v[i] & v[j]:
                continue
            forced |= v[i] & v[j]
            for k in set(ns) & set(adj[j]):
                triple |= v[i] & v[j] & v[k]
    floor = forced.bit_count() + 2 * triple.bit_count()
    if floor == top:
        return pick

    def visit(cost):
        nonlocal top, pick
        if cost >= top:
            return
        if floor == top:
            return
        if forced:
            done = thr = one = 0
            for value in b:
                thr |= done & value
                done |= one & value
                one |= value
            if (
                cost + (forced & ~done).bit_count() + 2 * (triple & ~thr).bit_count()
                >= top
            ):
                return
        if len(part) == len(g):
            top, pick = cost, part.copy()
            return

        def used(i):
            return {part[j] for j in adj[i] if j in part}

        i = max(
            (i for i in first if i not in part),
            key=lambda i: (len(used(i)), len(adj[i]), v[i].bit_count()),
        )
        forbidden = used(i)
        for c in range(min(len(labels), 1 + len(set(part.values())))):
            if c in forbidden:
                continue
            part[i] = c
            old = b[c]
            b[c] |= v[i]
            visit(
                cost
                + sum(((old ^ b[c]) & x).bit_count() for k, x in enumerate(b) if k != c)
            )
            b[c] = old
            del part[i]

    visit(0)
    return pick


def patches(adj, c):
    out = set()
    for a, b in combinations(range(1 + max(c.values())), 2):
        rem = {i for i in c if c[i] in (a, b)}
        n = len(rem)
        while rem:
            group = [min(rem)]
            for j in group:
                rem.remove(j)
                group.extend(sorted((set(adj[j]) & rem) - set(group)))
            if len(group) < n:
                out.add(tuple(sorted((i, a + b - c[i]) for i in group)))
    return sorted(out, key=lambda p: (len(p), p))


def merge(keys, selected):
    result = {}
    for (k, i), b in keys.items():
        target = result.setdefault((k, i if i in selected else -1), [0] * 4)
        for r, v in enumerate(b):
            target[r] |= v
    return result


@cache
def paint(bad, groups):
    adj = [[] for _ in groups]

    def conflict(g):
        return any(g[r] >> a & 1 and g[s] >> b & 1 for r, a, s, b in bad)

    assert all(not conflict(g) for g in groups)
    for i, j in combinations(range(len(groups)), 2):
        if conflict(tuple(x | y for x, y in zip(groups[i], groups[j], strict=True))):
            adj[i].append(j)
            adj[j].append(i)
    first = {}

    def used(i):
        return {first[j] for j in adj[i] if j in first}

    def color(n):
        if len(first) == len(groups):
            return True
        i = max(
            (i for i in range(len(groups)) if i not in first),
            key=lambda i: (len(used(i)), len(adj[i])),
        )
        forbidden = used(i)
        for c in range(min(n, 1 + len(set(first.values())))):
            if c not in forbidden:
                first[i] = c
                if color(n):
                    return True
                del first[i]
        return False

    # Find a clique using the largest actual balance on each axis.
    reps = {r: max(g[r].bit_length() for g in groups) - 1 for r in range(4)}
    clique = max(
        j
        for j in range(2, 5)
        if any(
            all((r, reps[r], s, reps[s]) in bad for r, s in combinations(ch, 2))
            for ch in combinations(sorted(reps), j)
        )
    )
    next(n for n in range(clique, len(groups) + 1) if color(n))
    best = improve(groups, adj, first)
    B = packed(groups, best)
    return (groups, adj, best, B, sum(counts(B)))


class Catalogue:
    def __init__(self, times):
        t = perf_counter()
        rows, self.offers, self.opt = engine(3)
        self.keys = reach(rows, self.offers, credits=3)
        self.hist = Counter(i for k, i in self.keys)
        graph = merge(self.keys, set())
        boundary = {}
        solve(graph, self.offers, self.opt, boundary=boundary)
        self.bad = {
            k: tuple(tuple(z[:4]) for z in v)
            for (k, _), v in boundary["splits"].items()
        }
        self.universe = set(self.bad) | {
            k
            for k, _ in graph
            if any(y in self.bad for x, c, u, v, th in self.offers(k) for y in (u, v))
        }
        self.use = {a: b for a, b in self.keys.items() if a[0] in self.universe}
        self.active = Counter(i for k, i in self.use)
        self.routes = {
            k: tuple(
                (y, d, c, ts)
                for x, c, u, v, ts in self.offers(k)
                for y, d in ((u, 1), (v, 0))
                if y in self.bad
            )
            for k in self.universe
        }
        assert (
            len(self.keys),
            len(graph),
            len(self.bad),
            len(self.universe),
            len(self.active),
        ) == (55257, 44653, 233, 2208, 27)
        times["cold"] = perf_counter() - t

    def audit(self, selected, model, item):
        edit = {model.trials[i][0]: model.trials[i][1] for i in item}
        grouped = merge(self.keys, selected)
        trace = {}

        def inspect(addr, g, adj, col):
            c = improve(g, adj, col).copy()
            if addr in edit:
                assert tuple(g) == model.snap[addr][0]
                c.update(edit[addr])
            trace[addr] = packed(g, c)
            return c

        z = solve(grouped, self.offers, self.opt, optimize=inspect)
        assert set(trace) == model.snap.keys()
        return [z["width"], sum(sum(counts(t)) for t in trace.values())]


class Trial:
    def __init__(self, src, selected):
        self.src = src
        graph = merge(src.use, selected)
        self.graph = graph
        self.bad = {}
        for (k, i), g in graph.items():
            terms = tuple(
                (r, a, s, b)
                for r, a, s, b in src.bad.get(k, ())
                if g[r] >> a & 1 and g[s] >> b & 1
            )
            if terms:
                self.bad[k, i] = terms
        self.edges = {
            a: [
                ((y, a[1]), d, c, t)
                for y, d, c, t in src.routes[a[0]]
                if (y, a[1]) in self.bad
            ]
            for a in graph
        }
        self.sent = {a: {} for a in self.bad}
        self.snap = {}
        self.extra = 0
        self.bill = 0
        self.base = {}
        for addr, bits in reversed(graph.items()):
            if addr in self.bad:
                cells = {
                    tuple(1 << (t.bit_length() - 1) if r == s else 0 for s in range(4))
                    for r, b in enumerate(bits)
                    for t in singles(b)
                }
                self.sent[addr][None] = cells
                g = tuple(sorted(set.union(*self.sent[addr].values())))
                snap = self.snap[addr] = paint(self.bad[addr], g)
                B = snap[3]
                self.bill += snap[4]
                self.extra += len(B) - 1
                self.base[addr] = snap[4]
            else:
                B = (bits,)
            for a, x in self.send(addr, B).items():
                assert a not in self.snap
                self.sent[a][addr] = x
        sites = {k for k, i in self.bad}
        self.trials = []
        self.batch = 0
        self.cone = {}
        for addr in reversed(self.snap):
            self.cone[addr] = {addr}.union(
                *(self.cone[a] for a, *_ in self.edges[addr])
            )
        for addr, (g, adj, c, B, cost) in self.snap.items():
            dest = tuple(
                sorted({y for y, d, j, t in src.routes[addr[0]] if y in sites})
            )
            if not dest:
                continue
            for p in patches(adj, c):
                new = packed(g, c | dict(p))
                D = [a - b for a, b in zip(counts(new), counts(B), strict=True)]
                self.trials.append(
                    (addr, p, dest, (sum(D), max(D), -len(dest), len(p)))
                )
            if self.batch == 0 and len(self.trials) > 64:
                self.batch = len(self.trials)
        self.batch = self.batch or len(self.trials)

    def send(self, addr, B):
        out = defaultdict(set)
        for a, d, c, ts in self.edges[addr]:
            for block in B:
                g = tuple(
                    (block[z + d] & (-1 << ts[z + d])) >> c if z + d < 4 else 0
                    for z in range(4)
                )
                if any(g):
                    out[a].add(g)
        return out

    def evaluate(self, indices, trace=None, require_same=False):
        edit = {self.trials[i][0]: self.trials[i][1] for i in indices}
        assert len(indices) == len(edit)
        changed = defaultdict(dict)
        bill = self.bill
        extra = self.extra
        for a, row in self.snap.items():
            if a in changed:
                groups = tuple(sorted(set.union(*(self.sent[a] | changed[a]).values())))
                current = paint(self.bad[a], groups)
            elif a not in edit:
                continue
            else:
                current = row
            B = current[3]
            v = current[4]
            if a in edit:
                if require_same and current[0] != row[0]:
                    return None
                assert current[0] == row[0]
                c = current[2] | dict(edit[a])
                assert all(c[j] != c[i] for i in c for j in current[1][i])
                B = packed(current[0], c)
                v = sum(counts(B))
            bill += v - row[4]
            extra += len(B) - len(row[3])
            if trace is not None:
                trace.append((a, v - row[4], len(current[0])))
            if sorted(B) == sorted(row[3]):
                continue
            dest = self.send(a, B)
            for y, *_ in self.edges[a]:
                if self.sent[y].get(a, set()) != dest[y]:
                    changed[y][a] = dest[y]
        return extra, bill


def singles(b):
    while b:
        yield b & -b
        b &= b - 1
