"""Competing pivot supports over two-generator projection kernels."""

import json
from collections import Counter, defaultdict
from itertools import combinations, product
from time import perf_counter
from zlib import compress

from ..campaign22 import ARCHIVE as XXII
from ..campaign23 import ARCHIVE as XXIII
from ..campaign24 import ARCHIVE
from ..ten import digits as source
from ..twelve import digits as route
from ..twelve import union as u
from ..twentyfour import incidence as old
from ..twentyfour.digits import histories, unpack
from ..twentyfour.digits import old as XVII
from ..twentythree.union import indices, prev, projection


def minimal(masks):
    out = []
    for x in sorted(set(masks), key=lambda q: (q.bit_count(), q)):
        if not any(x & m == m for m in out):
            out.append(x)
    if not out:
        raise ArithmeticError("no correction")
    return out


def combine(*sets):
    return minimal(
        a | b for a in sets[0] for b in (combine(*sets[1:]) if len(sets) > 2 else sets[1])
    )


def solve(pivots, kernel, binary, depth):
    width = len(pivots[0][2])
    q = depth - 1
    w = [unpack(m, width) for m in kernel]
    ordered = sorted(enumerate(pivots), key=lambda t: -t[1][1].bit_length())
    for coeff in product(range(1 << q), repeat=len(kernel)):
        if not any(coeff):
            continue
        residual = [sum(a * b for a, b in zip(coeff, v)) for v in zip(*w)]
        used = 0
        for t in range(q):
            m = u.parity(residual)
            for i, (j, b, v) in ordered:
                if j <= t and m >> (b.bit_length() - 1) & 1:
                    used |= 1 << i
                    residual = [x - y for x, y in zip(residual, v)]
                    m ^= b
            if m:
                break
            residual = [x // 2 for x in residual]
        else:
            yield used, binary(u.parity(residual)), coeff


def repair(state, fresh, kernel, binary, carry):
    flags = u.flags(state)
    predicted = [u.basis([binary(x) for x in layer]) for layer in flags]
    want = u.flags(fresh)
    needs = []
    details = []
    diff = []
    pivots = None
    for depth, (bare, true) in enumerate(zip(predicted, want), 1):
        extra = len(true) - len(bare)
        if not extra:
            if len(u.basis(bare + true)) != len(bare):
                raise ArithmeticError("wrong subspace")
            continue
        if not (depth > 1 and 1 <= extra <= len(kernel)):
            raise ArithmeticError("kernel")
        if pivots is None:
            pivots = [(j, m, v) for j, g in enumerate(state) for m, v in g]
        candidates = []
        for mask, r, c in solve(pivots, kernel, binary, depth):
            if len(u.basis(bare + [r])) == len(bare):
                continue
            if len(u.basis(true + [r])) != len(true):
                raise ArithmeticError("extra")
            candidates.append((mask, r, c))
        if extra == 1:
            masks = minimal(v[0] for v in candidates)
        else:
            masks = minimal(
                a[0] | b[0]
                for a, b in combinations(candidates, 2)
                if len(u.basis(bare + [a[1], b[1]])) == len(true)
            )
        details.append((depth, extra, masks, candidates))
        needs.append(masks)
        diff.append((depth, extra))
    cover = [0] if not needs else needs[0] if len(needs) == 1 else combine(*needs)
    for mask in cover:
        if not mask:
            continue
        use = [
            tuple(x << j for x in carry(v)) for i, (j, b, v) in enumerate(pivots) if mask >> i & 1
        ]
        recovered = [u.basis(x + y) for x, y in zip(predicted, u.flags(u.reduce_flags(use)))]
        if not u.same(recovered, want):
            raise ArithmeticError("transport")
    return cover, details, predicted


def diamond(n, names, before, base, i):
    mid = route.rebase(n, names, [*base, i])
    if len(mid) != len(before) - 1:
        return None
    for offset in range(1, len(names)):
        j = (i + offset) % len(names)
        if j in base:
            continue
        other = route.rebase(n, names, [*base, j])
        after = route.rebase(n, names, [*base, i, j])
        if len(other) == len(mid) == len(after) + 1:
            break
    else:
        raise ArithmeticError("pair")
    q, f = projection(before, mid)
    r, g = projection(before, other)
    s, h = projection(mid, after)
    t, k = projection(other, after)

    def both(v):
        return h(f(v))

    def binary(m):
        return old.binary(s, old.binary(q, m))

    for e in range(len(before)):
        v = unpack(1 << e, len(before))
        if both(v) != k(g(v)) or binary(1 << e) != u.parity(both(v)):
            raise ArithmeticError("square")
    if q == r or any(any(both(unpack(m, len(before)))) for m in (q, r)):
        raise ArithmeticError("kernel")
    maps = [
        ([q], lambda m: old.binary(q, m), f),
        ([r], lambda m: old.binary(r, m), g),
        ([q, r], binary, both),
    ]
    return j, [before, mid, other, after], maps


def square(panel, cols):
    j, charts, maps = panel
    raw = [{b: u.observe(v, b) for b in cols} for v in charts]
    for i, (_, _, fn) in enumerate(maps, 1):
        if any([v for t in raw[0][b] if any(v := fn(t))] != raw[i][b] for b in cols):
            raise ArithmeticError("observations")
    return raw


class Ledger:
    def __init__(self):
        self.count = Counter()
        self.cases = []
        self.events = Counter()
        self.examples = {}

    def observe(self, key, states, maps):
        results = [repair(states[0], x, *m) for x, m in zip(states[1:], maps)]
        self.count["stacks"] += 1
        self.count["old"] += sum(map(len, states[0]))
        a, b, c = [r[0] for r in results]
        joint = combine(a, b, c)
        for tag, subsets in zip(("first", "second", "both", "joint"), (a, b, c, joint)):
            self.charge(tag, key, subsets, results)
        for d, extra, choices, candidates in results[2][1]:
            self.charge(f"depth{d}", key, choices, results)
            self.count[f"gain{d}_{extra}"] += 1
        if (a, b, c) != ([0], [0], [0]):
            self.cases.append([key, a, b, c, joint])
        return results

    def charge(self, tag, key, subsets, allresults):
        cost = subsets[0].bit_count()
        if not cost:
            return
        self.count[tag] += cost
        k = sum(x.bit_count() == cost for x in subsets)
        self.events[tag, len(subsets), k] += 1
        if (tag, len(subsets), k) not in self.examples:
            self.examples[tag, len(subsets), k] = [tag, key, subsets, [r[1] for r in allresults]]

    def summary(self):
        return dict(
            cost=self.count,
            events=[[*k, v] for k, v in sorted(self.events.items())],
            examples=list(self.examples.values()),
            supports=self.cases,
        )


def panels():
    oldcases = json.loads((XXII / "union.json").read_text())["cases"]
    edited = {i: (f, c) for i, f, c in json.loads((XXIII / "union.json").read_text())["edited"]}
    graphs = source.extract(json.loads((source.NINE / "geometry.json").read_text())["full"])
    by = defaultdict(list)
    for i, (n, width, extra, initial, *_) in enumerate(oldcases):
        by[n].append((i, (*u.BASES, *extra), initial))
    ledger = Ledger()
    totals = Counter()
    cases = []
    addresses = []
    for n, items in by.items():
        names = route.routes(n, graphs[n])
        before = route.rebase(n, names, [])
        panel = diamond(n, names, before, (), 0)
        j, charts, maps = panel
        addresses.append([n, 0, j, maps[-1][0]])
        raw = square(panel, {b for i, axes, k in items for b in axes})
        solve = [None] * 4
        seen = set()
        for i, axes, initial in items:
            tables = []
            for k in range(4):
                dims, solve[k] = prev.intersections(len(charts[k]), raw[k], axes, solve[k])
                tables.append(dims)
            packed = [bytes(t for row in d for t in row) for d in tables]
            if packed[0].hex() != initial or packed[1].hex() != edited[i][0]:
                raise ArithmeticError("control")
            for m in range(1, 256):
                labels = tuple(sorted({axes[q] for q in indices(m)}))
                if labels in seen:
                    continue
                seen.add(labels)
                states = [get(labels)[0] for get in solve]
                ledger.observe([n, labels], states, maps)
            readings = []
            for d in range(3):
                sig = []
                err = []
                for q, t in enumerate(tables):
                    h, e, a = prev.union_table(len(charts[q]), t, d)
                    diag = [0] * 9
                    for z, v in enumerate(h):
                        diag[z.bit_count()] += v
                    if sum(diag) != e[-1]:
                        raise ArithmeticError("diagonal")
                    sig.append([e[-1], diag])
                    err.append(e[-1])
                if sig[1][1] != edited[i][1][d][4]:
                    raise ArithmeticError("restoration")
                totals["terms"] += 256 * 4
                totals[f"effect{d + 1}"] += int(bool(err[3] - err[2] - err[1] + err[0]))
                totals[f"joint_only{d + 1}"] += int(err[:3] == [0, 0, 0] and err[3] != 0)
                readings.append(sig)
            cases.append([i, compress(packed[2] + packed[3], 9).hex(), readings])
        for f in solve:
            f.cache_clear()
    return dict(data=ledger.summary(), operations=totals, panels=addresses, cases=cases)


def classes():
    baseline = json.loads((XXII / "digits.json").read_text())["strict"]
    trials = json.loads((ARCHIVE / "digits.json").read_text())["records"]
    oldcases = json.loads((ARCHIVE / "incidence.json").read_text())["digits"]["records"]
    ledger = Ledger()
    reports = []
    n = 3085553
    graphs = source.extract(json.loads((source.NINE / "geometry.json").read_text())["full"])
    names = route.routes(n, graphs[n])
    original = {
        tuple(v["deleted"]): v["local"]["functional"]
        for v in json.loads((XVII.XIII / "digits.json").read_text())[0]["groups"]
    }
    for k, wt, pair, i, before, after, mark, q, v in histories():
        panel = diamond(n, names, before, pair, i)
        if panel is None:
            continue
        j, charts, maps = panel
        words = [tuple(bs) for _, bs, _ in baseline] + [tuple(t[0]) for t in trials[k][8:] if t]
        menus = {b for a in words for b in (a, *combinations(a, 5))}
        raw = square(panel, set(u.BASES) | set(x for w in words for x in w))
        h = original[tuple(pair)]
        targets = [h, *[binary(h) for qs, binary, move in maps]]
        if targets[1] != mark:
            raise ArithmeticError("original function")
        values = {}
        for axes in sorted(menus):
            states = [
                u.reduce_flags([r for b in (*u.BASES, *axes) for r in rows[b]]) for rows in raw
            ]
            results = ledger.observe([k, axes], states, maps)

            def rank(flags, t):
                return next(
                    (d for d, g in enumerate(flags, 1) if len(u.basis(g + [t])) == len(g)), 4
                )

            values[axes] = [rank(u.flags(v), t) for v, t in zip(states, targets)] + [
                rank(results[2][2], targets[3])
            ]
        data = []
        for r, bs in enumerate(words):
            columns = list(zip(*(values[m] for m in (bs, *combinations(bs, 5)))))
            strict = [min(v[1:]) > v[0] for v in columns]
            if strict[1] != oldcases[k][-1][r][1]:
                raise ArithmeticError("strict")
            data.append([bs, strict, columns[3], columns[4]])
        reports.append([k, i, j, targets, maps[-1][0], data])
    return dict(data=ledger.summary(), cases=reports)


def run(times, inputs):
    t = perf_counter()
    inc = panels()
    times["incidence"] = perf_counter() - t
    t = perf_counter()
    cls = classes()
    times["digits"] = perf_counter() - t
    prior = json.loads((ARCHIVE / "incidence.json").read_text())
    coverage = [p for p in prior["incidence"]["panels"] if p["decision"]]
    control = [
        sum(p["detector"]["restricted"]["cost"] for p in coverage),
        prior["digits"]["ledger"]["shared_arrival"],
        sum(p["decision"]["minimum"] for p in coverage),
    ]
    if control != [50, 71, 1130] or inc["data"]["cost"]["first"] != 2583:
        raise ArithmeticError("old incidence")
    return dict(incidence=inc, digits=cls, control=control)
