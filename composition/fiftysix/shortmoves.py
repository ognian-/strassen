"""Shortest diagnostic migrations, including temporary partial installations."""

from collections import Counter
from functools import cache
from itertools import pairwise, product

from ..fiftyfive.livechanges import corners
from ..fiftyfour._dispatch import Station, legal
from ..fortyseven.common import past


class Verify:
    def __init__(self):
        self.p = p = Station()
        self.all = sorted(p.where)
        self.names = {a: i for i, a in enumerate(self.all)}
        self.splits = {v: self.pack(p.incoming[v]) for v in p.parts}
        self.terms = [(D, self.pack(E), v) for D, E, v in p.terms]
        self.head = self.pack(v for v in self.all if v[1] < 246)
        self.potential = cache(self.power)
        self.prices = cache(self.allcost)
        self.sums = cache(self.base)

    def pack(self, S):
        return sum(1 << self.names[x] for x in S)

    def base(self, K):
        return sum(self.splits[v] for v in K)

    def power(self, t):
        out = {0}
        for D, A, v in self.terms:
            if t in D and v > 0:
                out.update({q | (A & self.splits[t]) for q in out})
        return sorted(out, key=lambda a: (a.bit_count(), a))

    def allcost(self, Y):
        p = self.p
        n = p.base
        loss = Counter()
        for D, F, v in self.terms:
            if F & Y == F:
                n -= v
                while F:
                    i = F & -F
                    F ^= i
                    loss[i] += v
        return n, loss

    def diagnostic(self, Y, b, prefix):
        n, L = self.prices(Y)
        if n > b:
            return None
        r = sum(v for v, w in L.items() if n + w > b)
        return r & self.head if prefix else r

    def eligible(self, lists, b, prefix, fixed, d):
        union = 0
        for Y in lists:
            z = self.diagnostic(Y, b, prefix)
            if z is None:
                return False
            union = (z | union) if fixed else z
            if union.bit_count() > d:
                return False
        return True

    def wake(self, X, b, d, fixed):
        # Earliest two distinct moves from a specified end. Saturate
        # retained positions, keep true subsets on the newcomer.
        out = []
        for r in sorted(X):
            W = X - {r}
            origin = self.sums(W)
            if not self.eligible([origin], b, True, fixed, d):
                continue
            for t in self.p.parts:
                if t[0] != r[0] or t in X:
                    continue
                for s in sorted(W):
                    later = self.sums(W - {s})
                    if not self.eligible(
                        [origin, later | self.splits[t]], b, True, fixed, d
                    ):
                        continue
                    for y in self.potential(t):
                        if self.eligible([origin, later | y], b, True, fixed, d):
                            out.append((r, s, t, y.bit_count()))
                            break
        return out

    def middle(self, X, Z, b, d):
        # X and Z differ by a single split. Examine the obligatory
        # release of that arm. Two temporary positions already cost more.
        C = X & Z
        L = [2 * (self.splits[v].bit_count() + 1) for v in C]
        assert len(C) == 3 and not self.eligible([self.sums(C)], b, True, False, d)
        result = sum(sorted(L)[:2])
        for r in sorted(C):
            base = 2 * (self.splits[r].bit_count() + 1)
            M = self.sums(C - {r})
            for t in self.p.parts:
                if t[0] != r[0] or t in C:
                    continue
                if not self.eligible([M | self.splits[t]], b, True, False, d):
                    continue
                for y in self.potential(t):
                    if self.eligible([M | y], b, True, False, d):
                        result = min(result, base + 2 * y.bit_count())
                        break
        return result

    def lower(self, i, j, b, d, fixed):
        X, Z = corners[i], corners[j]
        if (i, j) in [(0, 1), (2, 3)]:
            return self.middle(X, Z, b, d)
        if (i, j) == (1, 2):
            rows = self.wake(X, b, d, fixed)
            assert (
                fixed
                and rows
                and {(r, s, t) for r, s, t, z in rows}
                == {((64, 245), (16, 343), (64, 389))}
            )
            return 1 + 2 * min(z for r, s, t, z in rows)
        assert j == 3 and i in (0, 1) and b == 1024 and d == 0
        tail = self.wake(Z, b, d, fixed)
        assert tail and all(r == (4, 243) and t not in X for r, s, t, z in tail)
        add = 2 * (1 + len(self.p.incoming[4, 243]) + min(z for r, s, t, z in tail))
        if i == 0:
            return add
        head = self.wake(X, b, d, fixed)
        assert head and all(r == (16, 343) and t not in Z for r, s, t, z in head)
        return add + 2 * (
            1 + len(self.p.incoming[16, 343]) + min(z for r, s, t, z in head)
        )

    def series(self, X, Z, way):
        seq = [X] + [a | b for a, b in pairwise(way)] + [Z]
        return [
            (next(iter(a - w)), next(iter(b - w)))
            for a, b, w in zip(seq, seq[1:], way)
            if a != b
        ]

    def attain(self, i, j, b, prefix, fixed, d, way):
        X, Z = corners[i], corners[j]
        operations = self.series(X, Z, way)
        T = sorted(frozenset.union(*way) - X - Z)
        base = (self.sums(X) ^ self.sums(Z)).bit_count() + len(X - Z)
        assert base == 29 * len(X - Z)
        add = 0 if not T else self.lower(i, j, b, d, fixed)
        removed = {old for old, new in operations} & X & Z
        offset = (
            2 * sum(self.splits[x].bit_count() for x in removed)
            + len(operations)
            - len(X - Z)
        )
        options = []
        for masks in product(*(self.potential(t) for t in T)):
            if offset + 2 * sum(x.bit_count() for x in masks) != add:
                continue
            W = dict(zip(T, masks, strict=True))
            planes = [sum(W.get(x, self.splits[x]) for x in R) for R in way]
            if self.eligible(planes, b, prefix, fixed, d):
                options.append(W)
        assert options, (i, j, b, prefix, fixed, d, T, add)
        return base + add, operations, options

    def script(self, X, Z, b, prefix, operations, chosen, reverse):
        Q = X
        Y = self.sums(X)
        trace = [Y]
        moves = []
        charge = 0
        for old, new in operations:
            assert old[0] == new[0] and old in Q and new not in Q
            for t in (old, new):
                active = chosen.get(t, self.splits[t])
                if t == new:
                    assert not Y & self.splits[old]
                    Q = Q - {old} | {new}
                    assert legal(Q)
                    trace.append(Y)
                    moves.append([*old, new[1]])
                for e in sorted(self.p.incoming[t], reverse=reverse):
                    u = self.names[e]
                    if active >> u & 1:
                        Y ^= 1 << u
                        assert not Y & ~self.sums(Q)
                        trace.append(Y)
                        moves.append(u)
                        charge += e[1] + 1
        assert Q == Z and Y == self.sums(Z)
        masks = [self.diagnostic(Y, b, prefix) for Y in trace]
        assert None not in masks
        # A known harmful loss corrected on each date, then the
        # service installing one guard when a redirect is set.
        watch = union = 0
        window = []
        first = None
        for j in reversed(range(len(trace))):
            watch = masks[j] | (watch & trace[j])
            union |= masks[j]
            window.append(watch.bit_count())
            old = watch & ~masks[j]
            if old:
                v = old & -old
                first = [
                    j,
                    next(k for k in range(j + 1, len(trace)) if masks[k] & v),
                    v.bit_length() - 1,
                ]
        one = [a | (y & c) for a, y, c in zip(masks, trace, masks[1:])] + [masks[-1]]
        counts = [v.bit_count() for v in masks]
        assert max(counts) == max(v.bit_count() for v in one)
        return [
            len(moves),
            max(self.prices(y)[0] for y in trace),
            union.bit_count(),
            max(counts),
            sum(counts),
            charge,
            max(window),
            sum(window),
            first,
            moves,
        ]


def run(times, inputs):
    S = Verify()
    tests = []
    scripts = []
    ids = {}

    def intern(x):
        key = repr(x)
        if key not in ids:
            ids[key] = len(scripts)
            scripts.append(x)
        return ids[key]

    for prefix, b, num, i, j, rows in past(55, "livechanges")["routes"]:
        for fixed, (_, d, _, path, control) in enumerate(rows):
            way = [frozenset(map(tuple, w)) for w in path]
            target, order, choices = S.attain(i, j, b, prefix, fixed, d, way)
            trials = []
            for select, rev in product(choices, (False, True)):
                r = S.script(corners[i], corners[j], b, prefix, order, select, rev)
                assert r[0] == target and r[2 if fixed else 3] == d
                trials.append(r)
            selected = min(trials, key=lambda t: (t[5], t[4]))
            stats = [
                [min(q), max(q)] for q in zip(*(t[4:8] for t in trials), strict=True)
            ]
            tests.append(
                [
                    prefix,
                    b,
                    i,
                    j,
                    fixed,
                    d,
                    control[1],
                    target,
                    len(trials),
                    stats,
                    *selected[:9],
                    intern(selected[-1]),
                ]
            )
    return {
        "addresses": S.all,
        "scripts": scripts,
        "tests": tests,
        "retained": overlap(S),
    }


def overlap(S):
    # At 1,016 the first release must be of 16,343. Cover the
    # surviving earlier addresses and the future ones first set here.
    X, Z = corners[1:3]
    first = X - {(16, 343)}
    final = Z - {(64, 346)}
    base = S.sums(first)
    F = S.diagnostic(S.sums(final), 1016, False)
    incoming = S.p.incoming[16, 319]
    groups = {}
    for e in sorted(incoming):
        key = tuple(j for j, (_, L, _) in enumerate(S.p.terms) if e in L)
        groups.setdefault(key, []).append(e)
    sets = [
        sorted(g, key=lambda e: bool((1 << S.names[e]) & F)) for g in groups.values()
    ]
    masks = [S.pack(g) for g in sets]
    allbits = {0: base}
    best = {0: (30, ())}
    for v in range(1, 1 << len(masks)):
        u = v & -v
        Y = allbits[v] = allbits[v ^ u] | masks[u.bit_length() - 1]
        z = (S.diagnostic(Y, 1016, False) | (F & Y)).bit_count()
        choices = []
        for i, g in enumerate(sets):
            if not (v >> i & 1):
                continue
            R = allbits[v ^ (1 << i)]
            prev, steps = best[v ^ (1 << i)]
            t = (S.diagnostic(R, 1016, False) | (F & (R | S.pack(g[:-1])))).bit_count()
            choices.append((max(z, t, prev), steps + tuple(S.names[e] for e in g)))
        best[v] = min(choices)
    opt, seq = best[max(best)]
    path = []
    Y = base
    for v in seq:
        Y |= 1 << v
        path.append((S.diagnostic(Y, 1016, False) | (F & Y)).bit_count())
    assert max([30, *path]) == opt
    return [len(groups), opt, seq, path]
