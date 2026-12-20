"""Minimum weighted-pivot supplements after a one-column contraction."""

import json
from collections import Counter, defaultdict
from fractions import Fraction
from functools import cache
from itertools import combinations
from time import perf_counter

from ..campaign22 import ARCHIVE as XXII
from ..campaign23 import ARCHIVE
from ..ten import digits as source
from ..twelve import digits as route
from ..twelve import union as u
from ..twentythree.union import indices, prev, projection
from .digits import histories, unpack


def binary(q, m):
    if not q:
        return m
    e = q & -q
    if e & m:
        m ^= q
    return (m & (e - 1)) | ((m >> 1) & -e)


def solve(pivots, q, depth):
    # The deleted primitive direction spans the entire kernel over every
    # Z/2^i. For each possible multiple of it, solve for unique pivot digits.
    width = len(pivots[0][2])
    bits = depth - 1
    choices = []
    for lam in range(1, 1 << bits):
        residual = [lam * i for i in unpack(q, width)]
        mult = [0] * len(pivots)
        for t in range(bits):
            m = u.parity(residual)
            for i, (j, b, v) in sorted(enumerate(pivots), key=lambda p: -p[1][1].bit_length()):
                if j <= t and m >> (b.bit_length() - 1) & 1:
                    mult[i] += 1 << (t - j)
                    residual = [x - y for x, y in zip(residual, v)]
                    m ^= b
            if m:
                break
            residual = [t // 2 for t in residual]
        else:
            f = binary(q, u.parity(residual))
            support = sum(1 << j for j, x in enumerate(mult) if x)
            choices.append((support, lam, f, mult))
    return choices


def model(state, current, q, detail=False):
    base = [[binary(q, a) for a in v] for v in u.flags(state)]
    bare = [u.basis(a) for a in base]
    actual = u.flags(current)
    needs = []
    proofs = []
    for d, (a, b) in enumerate(zip(bare, actual, strict=True), 1):
        if len(a) == len(b):
            continue
        if d == 1 or len(a) + 1 != len(b):
            raise ArithmeticError("rank jump")
        pivots = [(j, m, v) for j, g in enumerate(state) for m, v in g]
        viable = []
        for mask, lam, f, mult in solve(pivots, q, d):
            if len(u.basis([*a, f])) == len(a):
                continue
            if len(u.basis([*b, f])) != len(b):
                raise ArithmeticError("wrong correction")
            viable.append(mask)
            if detail:
                proofs.append([d, lam, f, [[i, x] for i, x in enumerate(mult) if x]])
        if len(set(viable)) != 1:
            raise ArithmeticError("nonunique support")
        needs.append((d, viable[0]))
    if needs:
        if len({m for d, m in needs}) != 1:
            raise ArithmeticError("different arms")
        support = needs[0][1]
        selected = []
        for i, (j, v) in enumerate((j, v) for j, g in enumerate(state) for _, v in g):
            if support >> i & 1:
                if q:
                    first = (q & -q).bit_length() - 1
                    h = v[first]
                    w = [x - (h if q >> k & 1 else 0) for k, x in enumerate(v) if k != first]
                else:
                    w = v
                selected.append(tuple(t << j for t in w))
        extra = u.flags(u.reduce_flags(selected))
        corrected = [u.basis(x + y) for x, y in zip(bare, extra)]
    else:
        support = 0
        corrected = bare
    if not u.same(corrected, actual):
        raise ArithmeticError("span")
    return bare, corrected, support, needs, proofs


def gap(separate, joint, d, width):
    a = len(u.basis([x for row in separate for x in row[d - 1]]))
    return (1 << (width - a)) - (1 << (width - len(joint[d - 1])))


def minimum(width, tables, queries):
    # For each physical stack needed in the 49 visible menus collect
    # its requested depths. Condition on contracting singleton corrections.
    wanted = defaultdict(set)
    for i, d, ax in queries:
        for m in range(1, 256):
            wanted[tuple(sorted({ax[j] for j in indices(m)}))].add(d)
    if not wanted:
        return None
    one = [k for k in sorted(wanted) if len(k) == 1 and tables[k][2]]
    if len(one) > 15:
        raise ArithmeticError("singleton menu")
    best = None
    feasible = 0
    strict = sum(
        tables[k][2].bit_count() for k in wanted if any(d in wanted[k] for d, _ in tables[k][3])
    )
    for choice in range(1 << len(one)):
        chosen = {k for i, k in enumerate(one) if choice >> i & 1}
        for k, depths in wanted.items():
            if len(k) == 1:
                continue
            if not any(tables[(x,)][2] and (x,) not in chosen for x in k) and not tables[k][2]:
                continue
            full = [tables[(x,)][1] for x in k]
            sel = [tables[(x,)][int((x,) in chosen)] for x in k]
            actual = tables[k][1]
            for active in (0, 1):
                if all(
                    gap(sel, tables[k][active], d, width) == gap(full, actual, d, width)
                    for d in depths
                ):
                    if active:
                        chosen.add(k)
                    break
            else:
                break
        else:
            feasible += 1
            cost = sum(tables[k][2].bit_count() for k in chosen)
            item = (cost, sorted(chosen))
            if best is None or item < best:
                best = item
    chosen = best[1]
    diagnostic = []
    for i, d, ax in queries:
        full = 0
        diag = [0] * 9
        first = None
        for m in range(1, 256):
            k = tuple(sorted({ax[j] for j in indices(m)}))

            def read(chosen):
                return (-1) ** m.bit_count() * gap(
                    [tables[(x,)][int((x,) in chosen)] for x in k],
                    tables[k][int(k in chosen)],
                    d,
                    width,
                )

            a = read(wanted)
            if a != read(chosen):
                raise ArithmeticError("minimum")
            full += a
            diag[m.bit_count()] += a
            if read(()) == a:
                continue
            relevant = [w for w in set([(x,) for x in k] + [k]) if tables[w][2]]
            for subset in range(1 << len(relevant)):
                pick = sorted(v for j, v in enumerate(relevant) if subset >> j & 1)
                if read(pick) == a:
                    trial = (sum(tables[v][2].bit_count() for v in pick), m, pick, a)
                    if first is None or trial < first:
                        first = trial
        if first is None:
            raise ArithmeticError("reveal")
        diagnostic.append([i, d, full, diag, first])
    return dict(
        singletons=one,
        feasible=feasible,
        wanted=len(wanted),
        preserve_flags=strict,
        minimum=best[0],
        stacks=[[k, tables[k][2]] for k in chosen],
        reveals=diagnostic,
    )


def detector(width, tables, queries):
    # A probe corrects one physical signed term at every requested depth.
    # Shared singleton supports are paid once. Every other stack has its
    # own cost. The unqueried terms retain their projected values.
    positives = sum((1 << i) for i, (*_, x) in enumerate(queries) if x)
    if not positives:
        return None
    cols = defaultdict(Counter)
    depths = defaultdict(set)
    for i, (_, d, ax, value) in enumerate(queries):
        for m in range(1, 256):
            k = tuple(sorted({ax[j] for j in indices(m)}))
            if len(k) < 2:
                continue

            def eval_at(s):
                return (-1) ** m.bit_count() * gap(
                    [tables[(x,)][s] for x in k], tables[k][s], d, width
                )

            delta = eval_at(1) - eval_at(0)
            if delta:
                cols[k][i] += delta
                depths[k].add(d)
    if any(sum(v[i] for v in cols.values()) != right for i, (*_, right) in enumerate(queries)):
        raise ArithmeticError("starting prediction")

    def bill(k):
        return {v for v in [k, *[(x,) for x in k]] if any(d in depths[k] for d, _ in tables[v][3])}

    singles = sorted({v for k in cols for v in bill(k) if len(v) == 1})

    # Probes touching true zeros cannot combine to serve a true positive
    # without also causing a false positive, even with arbitrary rational
    # coefficients. Test this by row elimination on just those probes.
    unsafe = [k for k, v in cols.items() if any(x and not positives >> i & 1 for i, x in v.items())]
    pivots = {}
    basis = []
    combinations = []
    for phase in (0, 1):
        for i in range(len(queries)):
            if (positives >> i & 1) != phase:
                continue
            row = [cols[k][i] for k in unsafe]
            relation = Counter({i: 1})
            for t, x in enumerate(row):
                if not x:
                    continue
                if t not in pivots:
                    if phase:
                        raise ArithmeticError("zero probes have a free response")
                    basis.append(i)
                    pivots[t] = (
                        [Fraction(y, x) for y in row],
                        {j: Fraction(y, x) for j, y in relation.items() if y},
                    )
                    break
                values, terms = pivots[t]
                for j, y in enumerate(values):
                    row[j] -= x * y
                for j, y in terms.items():
                    relation[j] -= x * y
            else:
                if phase:
                    coeffs = [
                        [j, -v.numerator, v.denominator]
                        for j, v in sorted(relation.items())
                        if v and j != i
                    ]
                    if any(
                        cols[k][i] != sum(Fraction(x, y) * cols[k][j] for j, x, y in coeffs)
                        for k in unsafe
                    ):
                        raise ArithmeticError("probe dependence")
                    combinations.append([i, coeffs])

    def solve(safe):
        best = None
        visited = 0
        for stars in range(1 << len(singles)):
            have = {k for i, k in enumerate(singles) if stars >> i & 1}
            charge = sum(tables[v][2].bit_count() for v in have)
            options = {}
            for k, delta in cols.items():
                if not bill(k) <= have | {k}:
                    continue
                touched = sum(1 << i for i, t in delta.items() if t)
                if safe and touched & ~positives:
                    continue
                cover = touched & positives
                if cover:
                    cost = tables[k][2].bit_count() if k in bill(k) else 0
                    options[cover] = min(options.get(cover, (cost, k)), (cost, k))

            @cache
            def opt(target):
                if not target:
                    return 0, ()
                a = target & -target
                b = None
                for cover, (cost, k) in options.items():
                    if cover & a:
                        item = opt(target & ~cover)
                        if item:
                            c = (cost + item[0], (k,) + item[1])
                            if b is None or c < b:
                                b = c
                return b

            item = opt(positives)
            visited += opt.cache_info().currsize
            if item:
                trial = (charge + item[0], item[1], sorted(have))
                if best is None or trial < best:
                    best = trial
        if best is None:
            return None
        values = [sum(cols[k][i] for k in best[1]) for i in range(len(queries))]
        hits = sum(1 << i for i, x in enumerate(values) if x)
        return dict(
            cost=best[0],
            terms=best[1],
            singletons=best[2],
            missing=(positives & ~hits).bit_count(),
            false=(hits & ~positives).bit_count(),
            wrong_sign=sum(a * b < 0 for a, (*_, b) in zip(values, queries)),
            response=values,
            nodes=visited,
        )

    restricted = solve(True)
    if restricted["missing"] or restricted["false"]:
        raise ArithmeticError("cover does not detect")
    return dict(
        cases=[[i, d, e] for i, d, ax, e in queries],
        cover=solve(False),
        restricted=restricted,
        unsafe=unsafe,
        basis=basis,
        dependencies=combinations,
    )


def panels():
    old = json.loads((XXII / "union.json").read_text())["cases"]
    edited = json.loads((ARCHIVE / "union.json").read_text())
    paths = {c["centre"]: c["loops"] for c in u.charts()}
    graphs = source.extract(json.loads((source.NINE / "geometry.json").read_text())["full"])
    jobs = defaultdict(list)
    for i, packed, checks in edited["edited"]:
        c, w, extra, initial, *_ = old[i]
        jobs[c].append((i, (*u.BASES, *extra), initial, packed, checks))
    ledger = Counter()
    examples = []
    output = []
    for n, items in jobs.items():
        names = route.routes(n, graphs[n])
        before = paths[n]
        after = route.rebase(n, names, [0])
        q, carry = projection(before, after)
        labels = {b for _, ax, *_ in items for b in ax}
        rows = {b: u.observe(before, b) for b in labels}
        fresh = {b: u.observe(after, b) for b in labels}
        memo = {}
        oldstate = newstate = None
        trials = []
        hidden = []
        ranks = Counter()
        for i, ax, initial, packed, checks in items:
            dims, oldstate = prev.intersections(len(before), rows, ax, oldstate)
            actual, newstate = prev.intersections(len(after), fresh, ax, newstate)
            if (
                bytes(value for r in dims for value in r).hex() != initial
                or bytes(value for r in actual for value in r).hex() != packed
            ):
                raise ArithmeticError("old rank validation")
            result = []
            for m in range(256):
                k = tuple(sorted({ax[j] for j in indices(m)}))
                if k not in memo:
                    oldp = oldstate(k)[0]
                    item = model(oldp, newstate(k)[0], q, len(examples) < 4)
                    memo[k] = item
                    if k:
                        ledger["stacks"] += 1
                        ledger["old_cost"] += sum(map(len, oldp))
                        ledger["extra"] += item[2].bit_count()
                        ledger["corrected"] += bool(item[2])
                        ranks[item[2].bit_count()] += 1
                        if item[4]:
                            examples.append([n, k, q, item[4]])
                a = memo[k][1]
                separate = [u.basis([r for b in k for r in memo[(b,)][1][d]]) for d in range(3)]
                result.append(tuple(map(len, separate + a)))
            if result != actual:
                raise ArithmeticError("full transport")
            for d, check in enumerate(checks, 1):
                h, e, a = prev.union_table(len(after), result, d - 1)
                diagonal = [0] * 9
                for m, x in enumerate(h):
                    diagonal[m.bit_count()] += x
                if diagonal != check[4] or e[-1] != check[3]:
                    raise ArithmeticError("signed diagonal")
                if check[0]:
                    hidden.append((i, d, ax, check[3]))
                if check[0] and check[3]:
                    trials.append((i, d, ax))
                oldh, olde, olda = prev.union_table(len(before), dims, d - 1)
                if olde[-1] != check[1]:
                    raise ArithmeticError("undo")
                ledger["signs"] += len(h)
        best = minimum(len(after), memo, trials)
        weak = detector(len(after), memo, hidden)
        oldstate.cache_clear()
        newstate.cache_clear()
        output.append(dict(centre=n, count=sorted(ranks.items()), decision=best, detector=weak))
    return dict(ledger=ledger, sample=examples, panels=output)


def classes(inputs):
    strict = json.loads((XXII / "digits.json").read_text())["strict"]
    checked = json.loads((ARCHIVE / "digits.json").read_text())["edits"]["records"]
    trials = json.loads((inputs / "digits.json").read_text())["records"]
    out = []
    ledger = Counter()
    saved = {}
    # Reuse an old pivot across every subsequent contraction of the same
    # marked source and class stack. A miss can be repaired only by its
    # entire support, since each additional flag dimension is unique.
    flag_masks = defaultdict(int)
    arrival_masks = defaultdict(int)
    strict_masks = defaultdict(int)
    misses = []
    for k, visits, pair, j, before, after, h, q, v in histories():
        words = [tuple(bs) for _, bs, _ in strict] + [tuple(t[0]) for t in trials[k][8:] if t]
        menus = {v for bs in words for v in (bs, *combinations(bs, 5))}
        if q:
            _, carry = projection(before, after)
        else:

            def carry(r):
                return r

        original = tuple(pair)
        raw = {}
        for b in (*u.BASES, *{x for w in words for x in w}):
            if (original, b) not in saved:
                saved[original, b] = u.observe(before, b)
            raw[b] = saved[original, b]
        new = {b: u.observe(after, b) for b in raw}
        if any([v for r in raw[b] if any(v := carry(r))] != new[b] for b in raw):
            raise ArithmeticError("restriction")
        values = {}
        supports = {}
        counts = Counter()
        for w in sorted(menus):
            idx = original, w
            if idx not in saved:
                saved[idx] = u.reduce_flags([r for b in (*u.BASES, *w) for r in raw[b]])
            state = saved[idx]
            edited = u.reduce_flags([r for b in (*u.BASES, *w) for r in new[b]])
            bare, fresh, support, *_ = model(state, edited, q)
            counts[support.bit_count()] += 1
            ledger["stacks"] += 1
            ledger["original"] += sum(map(len, state))
            ledger["extra"] += support.bit_count()
            if idx not in flag_masks:
                ledger["shared_original"] += sum(map(len, state))
            flag_masks[idx] |= support

            def arrival(flags):
                return next(
                    (d for d, g in enumerate(flags, 1) if len(u.basis(g + [h])) == len(g)), 4
                )

            x, y = arrival(bare), arrival(fresh)
            values[w] = (x, y)
            supports[w] = support
            if x != y:
                if x < y or not support:
                    raise ArithmeticError("extra direction")
                ledger["misses"] += 1
                arrival_masks[idx] |= support
                misses.append([k, pair, w, x, y, support])
        status = []
        for t, bs in enumerate(words):
            history = [values[w] for w in [bs, *combinations(bs, 5)]]
            actual = [v[1] for v in history]
            if t < 7 and actual != checked[k][-1][t]:
                raise ArithmeticError("old class replay")
            if t >= 7 and actual != next(r[1] for r in trials[k][8:] if r and r[0] == list(bs)):
                raise ArithmeticError("new class replay")
            claimed = min(x for x, y in history[1:]) > history[0][0]
            real = min(y for x, y in history[1:]) > history[0][1]
            if claimed != real:
                if claimed or history[0][0] == history[0][1]:
                    raise ArithmeticError("repair needs another subset")
                strict_masks[original, bs] |= supports[bs]
            status.append([claimed, real])
        out.append([k, j, sorted(counts.items()), status])
    if strict_masks != arrival_masks:
        raise ArithmeticError("strict and arrival supports differ")
    ledger["distinct"] = len(flag_masks)
    ledger["shared_flags"] = sum(x.bit_count() for x in flag_masks.values())
    ledger["shared_arrival"] = sum(x.bit_count() for x in arrival_masks.values())
    supplements = [[p, w, m] for (p, w), m in sorted(flag_masks.items()) if m]
    return dict(ledger=ledger, records=out, misses=misses, supplements=supplements)


def run(times, inputs):
    started = perf_counter()
    incidence = panels()
    times["reveals"] = perf_counter() - started
    started = perf_counter()
    digits = classes(inputs)
    times["classes"] = perf_counter() - started
    return dict(incidence=incidence, digits=digits)
