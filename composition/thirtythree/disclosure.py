"""Simultaneous arrival codes, two late visits, and return charges."""

from collections import defaultdict
from functools import cache
from itertools import combinations, product
from ..thirtytwo.disclosure import h, coloring
from .common import get, past


def signals(extension=None):
    panel = h.get("harmonics", h.XXVI)["wire"]
    lo = h.lattice(6)[0]
    E = defaultdict(set)
    for k, group in enumerate(panel["groups"]):
        f = set(group)
        ans = {m: h.menu(m, f, lo) for m in f}
        fut = {m: tuple(ans.get(m | x) for x in lo[1:]) for m in f}
        for z, options in h.arrivals(6, ans).items():
            for (x, a), (y, b) in combinations(options, 2):
                if ans[x] != ans[y] or fut[x] == fut[y]:
                    continue
                assert a != b
                E[0].add((z, *sorted((a, b))))
                for i, (u, v) in enumerate(zip(fut[x], fut[y]), 1):
                    if u != v:
                        E[i].add((z, *sorted((a, b))))

    @cache
    def solve(edges):
        return coloring(edges)

    # E[0] contains all named insertion conflicts. A single coloring of
    # this union is necessary and sufficient on each disclosed fibre.
    edges = sorted(E[0])
    assert E[0] == set.union(*(E[j] for j in range(1, 64)))

    @cache
    def code(graph):
        return solve(tuple(sorted(set((a, b) for z, a, b in graph))))

    @cache
    def split(g, i):
        return tuple(tuple(r for r in g if r[0] >> i & 1 == v) for v in range(2))

    universe = tuple(edges)
    if extension:
        return extension(universe, code, split)
    public = max(
        code(tuple(r for r in edges if r[0] == z))[0] for z in {r[0] for r in edges}
    )
    rows = []
    for i in range(64):
        g = split(universe, i)
        parts = [
            {j: max(code(t)[0] for t in split(q, j)) for j in range(64) if j != i}
            for q in g
        ]
        fixed = {j: max(a[j] for a in parts) for j in parts[0]}
        hi = max(min(a.values()) for a in parts)
        rows.append(
            [
                max(map(lambda r: code(r)[0], g)),
                min(fixed.values()),
                [j for j in fixed if fixed[j] == min(fixed.values())],
                hi,
                [[j for j in a if a[j] <= hi] for a in parts],
            ]
        )

    def optimum(v):
        val = min(r[v] for r in rows)
        ids = [j for j, r in enumerate(rows) if r[v] == val]
        i = ids[0]
        js = [rows[i][2][0]] * 2 if v == 1 else [p[0] for p in rows[i][4]]
        return [
            val,
            ids,
            js,
            [[code(t) for t in split(g, j)] for g, j in zip(split(universe, i), js)],
        ]

    return dict(
        public=public,
        hidden=code(universe),
        one=min(r[0] for r in rows),
        rows=rows,
        fixed=optimum(1),
        adaptive=optimum(3),
    )


def caches():
    out = []
    prev = get("disclosure")["faces"]
    charts = sorted(
        {x for a, b, c, z, v in prev for x in (a, b, z[2][0][1], z[2][1][1])}
    )
    for a, b, c, z, v in prev:
        assert (
            z[0] == 15 - c
            and (b & ~a).bit_count() + max((a & ~b).bit_count() - c, 0) == 14 - c
        )

        @cache
        def banks(r):
            bits = [1 << i for i in range(r.bit_length()) if r >> i & 1]
            return tuple(map(sum, combinations(bits, min(c, len(bits)))))

        others = [x for x in charts if x not in (a, b)]

        def terminal(x, y):
            return (y & ~x).bit_count() + max(
                0, (a & ~y).bit_count() - min(c, (a & x & ~y).bit_count())
            )

        @cache
        def continuation(bank, x):
            paths = [
                (x | s, tuple(terminal(x | s, y) for y in others))
                for s in banks(bank & ~x)
            ]
            return min((max(d), w, d) for w, d in paths), [
                min(d[j] for w, d in paths) for j in range(2)
            ]

        choices = []
        for s in banks(a & ~b):
            bank = b | s
            branches = []
            for x in others:
                cost = (b & ~a).bit_count() + (x & ~bank).bit_count()
                (m, w, d), opt = continuation(bank, x)
                branches.append([cost + m, x, w, d, [cost + y for y in opt]])
            choices.append([max(row[0] for row in branches), bank, branches])
        fees = {
            (x, y): [r[2][x][-1][y] for r in choices]
            for x, y in product(range(2), repeat=2)
        }
        good = {p: {i for i, u in enumerate(w) if u == min(w)} for p, w in fees.items()}
        out.append(
            [
                a,
                b,
                c,
                min(choices),
                max(map(min, fees.values())),
                [[p, min(w), len(good[p])] for p, w in fees.items()],
                [[p, q] for p, q in combinations(good, 2) if not good[p] & good[q]],
            ]
        )
    return out


def tariffs():
    table = past(29, "advice")["shared"]
    path = []
    for j in range(26):
        choices = [
            [
                (k, seq[j][1] * seq[j][-1][d][0])
                for k, seq in table.items()
                if seq[j][-1][d]
            ]
            for d in range(3)
        ]
        assert choices[0] == choices[1] == choices[2] and len(choices[0]) == 1
        path += choices[0]
    changes = [(x[0], y[0]) for x, y in zip(path, path[1:]) if x[0] != y[0]]
    base = sum(v for _, v in path)
    assert base + 1 + len(changes) == 6871
    return dict(path=path, changes=changes, base=base)


def variable(q, count, common, upper=18, distance=3):
    # The first symbol starts at zero. A received prefix must never
    # lie in both radius-one balls, including at the first stop.
    def words(cap, p=(), fee=0):
        if len(p) >= distance:
            yield fee + p[-1], p
        for x in range(q):
            c = fee + 1 + x + abs(x - (p[-1] if p else 0))
            if c + x <= cap:
                yield from words(cap, (*p, x), c)

    for cap in range(3, upper + 1):
        pool = sorted(words(cap))
        compatible = []
        for i, (fee, w) in enumerate(pool):
            compatible.append(
                sum(
                    1 << j
                    for j, (_, v) in enumerate(pool[:i])
                    if (not common or len(w) == len(v))
                    and sum(x != y for x, y in zip(w, v)) >= distance
                )
            )
        best = None

        def choose(mask, cost, seq):
            nonlocal best
            if len(seq) == count:
                if best is None or cost < best[0]:
                    best = [cost, seq]
                return
            while mask:
                b = 1 << (mask.bit_length() - 1)
                mask -= b
                i = b.bit_length() - 1
                if mask.bit_count() + 1 < count - len(seq):
                    break
                if best and cost + pool[i][0] + 3 * (count - 1 - len(seq)) >= best[0]:
                    continue
                choose((mask | b) & compatible[i], cost + pool[i][0], seq + [pool[i]])

        choose((1 << len(pool)) - 1, 0, [])
        if best:
            return [cap, len(pool), *best]
    raise ValueError(q)


def run(times, inputs):
    result = []
    for q, n, common in product((2, 3, 4), (4, 5), (False, True)):
        row = variable(q, n, common)
        seen = {}
        for i, (fee, w) in enumerate(row[-1]):
            for j in range(len(w)):
                for a in range(q):
                    v = w[:j] + (a,) + w[j + 1 :]
                    for t in range(1, len(v) + 1):
                        assert seen.setdefault(v[:t], set()) is not None
                    seen[v].add(i)
        for w, ids in seen.items():
            if ids:
                assert (
                    len(set.union(*(s for k, s in seen.items() if k[: len(w)] == w)))
                    == 1
                )
        result.append([q, n, common, row])
    return dict(variable=result, laws=tariffs(), faces=caches(), harmonics=signals())
