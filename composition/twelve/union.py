"""Incidence on parity classes. Keep existential lifts separate from simultaneous ones."""

import json
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations
from math import comb
from time import perf_counter

from ..campaign10 import ARCHIVE
from ..eleven.digits import layers, parity
from ..geometry import basis
from ..rdic_fox_pilot import BASES, observations, select, smith

EXTRA = (3, 5, 6, 7, 9, 11, 13, 14, 15, 18, 20, 25)


def charts():
    return json.loads((ARCHIVE / "digits.json").read_text())["complexes"]


def zeta(table):
    a = table.copy()
    for i in range((len(table) - 1).bit_length()):
        for m in range(len(table)):
            if m >> i & 1:
                a[m] += a[m ^ (1 << i)]
    return a


def coefficients(table):
    return [(-1) ** m.bit_count() * v for m, v in enumerate(table)]


def polynomial(gaps):
    # Sign convention is substituted IE minus the genuine union.
    d = (len(gaps) - 1).bit_length()
    coeff = [0] * (d + 1)
    for m, c in enumerate(coefficients(gaps)):
        coeff[m.bit_count()] += c
    return coeff


def diagnose(counts):
    """Factor single-variable terms of the multilinear polynomial over Q."""
    gaps = [a - b for a, b in zip(counts["intersections"], counts["common"], strict=True)]
    support = [m for m, x in enumerate(gaps) if x]
    if not support:
        return None
    minimal = [m for m in support if not any(j != m and j & m == j for j in support)]
    val = {m: Fraction(gaps[m]) for m in support}
    fixed = len(gaps) - 1
    for m in support:
        fixed &= m
    factors = {}
    for j in range((len(gaps) - 1).bit_length()):
        bit = 1 << j
        if bit & fixed or not any(m & bit for m in val):
            continue
        m = next(k for k in val if not k & bit)
        ratio = val.get(m | bit, 0) / val[m]
        if ratio and all(val.get(k | bit, 0) == ratio * val.get(k & ~bit, 0) for k in val):
            factors[j] = str(ratio)
            val = {k: v for k, v in val.items() if not k & bit}
    for m, gap in enumerate(gaps):
        x = Fraction(1)
        key = m
        for j, r in factors.items():
            if m >> j & 1:
                x *= Fraction(r)
                key ^= 1 << j
        if x * val.get(key, 0) != gap:
            raise ArithmeticError("factorization")
    coeff = polynomial(gaps)
    taylor = [sum(comb(i, j) * a for i, a in enumerate(coeff)) for j in range(len(coeff))]
    return dict(
        terms=len(support),
        minimal=minimal,
        fixed=fixed,
        factors=factors,
        residual={m: int(v) for m, v in val.items()},
        diagonal=coeff,
        order=next(i for i, v in enumerate(taylor) if v),
        full=taylor[0],
    )


def reduce_flags(rows, state=None, depth=3):
    """Store independent binary pivots by arrival level with their actual lifted rows.

    At level j the pending rows represent multiples of 2**j. Only an even
    residual can reach the next level. Insert cached later rows after division.
    """
    base = state or [[] for _ in range(depth)]
    pivots = {}
    saved = []
    pending = list(rows)
    for j in range(depth):
        if j == 0:
            pivots = {m.bit_length(): (m, v) for m, v in base[0]}
        else:
            pending.extend(v for m, v in base[j])
        next_rows = []
        added = base[0].copy() if j == 0 else []
        for v in pending:
            m = parity(v)
            while m:
                i = m.bit_length()
                if i not in pivots:
                    pivots[i] = (m, v)
                    added.append((m, v))
                    break
                a, w = pivots[i]
                m ^= a
                v = tuple(x - y for x, y in zip(v, w))
            if not m and j + 1 < depth and any(v):
                next_rows.append(tuple(x // 2 for x in v))
        pending = next_rows
        saved.append(added)
    return saved


def flags(state):
    span = []
    out = []
    for group in state:
        span = span + [m for m, v in group]
        out.append(span)
    return out


def same(a, b):
    return all(len(x) == len(y) == len(basis(x + y)) for x, y in zip(a, b, strict=True))


def detail(single, joint, width):
    n = len(joint)
    true = [0] * n
    stack = [0] * n
    for m in range(1, n):
        true[m] = 1 << (
            width - len(basis(v for j, g in enumerate(single) if m >> j & 1 for v in g))
        )
        stack[m] = 1 << (width - len(joint[m]))
    gaps = [a - b for a, b in zip(true, stack)]
    if min(gaps) < 0:
        raise ArithmeticError("simultaneous lift")
    u = zeta([-x for x in coefficients(true)])
    d = zeta(coefficients(gaps))
    # Möbius inversion recovers counts of exact membership patterns.
    patterns = [1 << width] + true[1:]
    for i in range(len(single)):
        for m in range(n):
            if not m >> i & 1:
                patterns[m] -= patterns[m | (1 << i)]
    if min(patterns) < 0 or any(
        u[m] != sum(a for j, a in enumerate(patterns) if m & j) for m in range(n)
    ):
        raise ArithmeticError("pattern recovery")
    return dict(
        intersections=true,
        common=stack,
        patterns=patterns,
        union=u,
        overcount=d,
        diagonal=polynomial(gaps),
    )


def match(results):
    # Keep chart positions in their inherited order. Compare within each
    # centre, level and arity; labels here are positions, not radix names.
    records = {}
    for kind in ("single", "pair", "all"):
        buckets = defaultdict(list)
        for centre, levels in results.items():
            for j, report in enumerate(levels, 1):
                for m in range(1, 64):
                    ids = [i for i in range(6) if m >> i & 1]
                    limit = {"single": 1, "pair": 2, "all": 6}[kind]
                    key = tuple(
                        report["intersections"][sum(1 << i for i in sub)]
                        for r in range(1, min(len(ids), limit) + 1)
                        for sub in combinations(ids, r)
                    )
                    buckets[centre, j, len(ids), key].append(
                        (m, report["union"][m], report["overcount"][m])
                    )
        counts = Counter()
        examples = {}
        for (c, j, n, key), bucket in buckets.items():
            for a, b in combinations(bucket, 2):
                counts["pairs"] += 1
                for q, k in enumerate(("union", "defect"), 1):
                    if a[q] != b[q]:
                        counts[k] += 1
                        examples.setdefault(k, [c, j, a, b])
        records[kind] = dict(counts=counts, examples=examples)
    return records


def run(times, inputs):
    result = {}
    for r in charts():
        start = perf_counter()
        n = r["centre"]
        charts0 = observations(r["loops"])
        width = len(r["loops"])
        for b in (4, 8, 16):
            step = b.bit_length() - 1
            for j, v in enumerate(charts0[b], 1):
                if v != (charts0[2][j * step - 1] if j * step <= 32 else (0,) * width):
                    raise ArithmeticError("nested charts")
        tables = [[[], [], []]]
        for m in range(1, 64):
            rows = select(charts0, [v for i, v in enumerate(BASES) if m >> i & 1])
            f = flags(reduce_flags(rows))
            if not same(f, layers(rows, width)[0]):
                raise ArithmeticError("flags")
            piv = smith(rows)
            if any(d % 8 == 0 for d in piv):
                raise ArithmeticError("need a deeper filtration before mixing")
            if list(map(len, f)) != [sum(d % (1 << j) != 0 for d in piv) for j in range(1, 4)]:
                raise ArithmeticError("Smith counts")
            tables.append(f)
        result[n] = [detail([g[1 << i] for i in range(6)], g, width) for g in zip(*tables)]
        times[n] = perf_counter() - start
    # A two-column control. Same separate flags, different common lifts.
    tiny = []
    for slope in (4, 8):
        rows = [(1, 0), (1, slope)]
        tiny.append(
            detail(
                [flags(reduce_flags([v]))[-1] for v in rows],
                [
                    flags(reduce_flags([v for j, v in enumerate(rows) if m >> j & 1]))[-1]
                    for m in range(4)
                ],
                2,
            )
        )
    q = Fraction(1, 2)
    a = result[3085553][-1]
    direct = Fraction(sum(a["overcount"]), 64)
    if sum(c * q**j for j, c in enumerate(a["diagonal"])) != direct:
        raise ArithmeticError("averaging")
    return dict(
        bits=BASES,
        levels=result,
        matching=match(result),
        controls=tiny,
        factor=diagnose(a),
        four_way=four_way(),
    )


def lift(rows, direction, level):
    """Choose one more binary digit, reserving room for all subsequent digits."""
    state = reduce_flags(rows, depth=level)
    v = [direction >> j & 1 for j in range(len(rows[0]))]
    for j in range(1, level):
        # A pivot first obtained after h divisions has to read zero
        # through level k-h. Its leading bit is independent of the others.
        for m, row in sorted(sum(state[: level - j], [])):
            value = sum(a * b for a, b in zip(row, v, strict=True))
            if value % (1 << j):
                raise ArithmeticError("parity is not liftable")
            if value >> j & 1:
                v[m.bit_length() - 1] ^= 1 << j
    if any(sum(a * b for a, b in zip(row, v, strict=True)) % (1 << level) for row in rows):
        raise ArithmeticError("lift")
    return v


def four_way():
    loops = next(r["loops"] for r in charts() if r["centre"] == 2474431)
    labels = (2, 10, 12, 5)
    raw = {b: observe(loops, b) for b in labels}
    rows = select(raw, labels)
    _, certificates = layers(rows, len(loops))
    (dual,) = certificates
    if dual["k"] != 2:
        raise ArithmeticError("expected first obstruction modulo four")
    lifts = {
        b: lift(select(raw, [a for a in labels if a != b]), dual["direction"], 3) for b in labels
    }
    return dict(centre=2474431, labels=labels, dual=dual, omitted=lifts)


def observe(loops, b):
    return [
        v
        for j in range(1, 33)
        if any(
            v := tuple(
                sum((1 if x > y else -1) * (abs(x - y) // b**j) for x, y in zip(w, w[1:]))
                for w in loops
            )
        )
    ]


def rdic(times, inputs):
    result = {}
    for r in charts():
        n = r["centre"]
        obs = observations(r["loops"])
        # New observation bases only. No change to graph, loops or faces.
        raw = {b: observe(r["loops"], b) for b in (*BASES, *EXTRA)}
        if any(raw[b] != select(obs, [b]) for b in BASES):
            raise ArithmeticError("carry")
        stacks = [tuple(b for i, b in enumerate(BASES) if m >> i & 1) for m in range(1, 64)]
        first = {s: sum((raw[b] for b in s), []) for s in stacks}
        start = perf_counter()
        cached = {s: reduce_flags(v) for s, v in first.items()}
        singles = {b: flags(reduce_flags(raw[b])) for b in EXTRA}
        setup = perf_counter() - start
        jobs = [(s, b) for s in stacks for b in EXTRA]
        start = perf_counter()
        update = [flags(reduce_flags(raw[b], cached[s])) for s, b in jobs]
        incremental = perf_counter() - start
        start = perf_counter()
        fresh = [flags(reduce_flags(first[s] + raw[b])) for s, b in jobs]
        times[n] = dict(setup=setup, append=incremental, direct=perf_counter() - start)
        hist = Counter()
        witnesses = []
        for (s, b), f, g in zip(jobs, update, fresh, strict=True):
            if not same(f, g):
                raise ArithmeticError("updated flags")
            gap = tuple(
                len(z) - len(basis(x + y)) for x, y, z in zip(flags(cached[s]), singles[b], g)
            )
            hist[",".join(map(str, gap))] += 1
            if any(gap):
                v, w = layers(first[s] + raw[b], len(r["loops"]))
                if not same(f, v):
                    raise ArithmeticError("dual")
                witnesses.append(dict(first=s, extra=b, gap=gap, certificates=w))
        result[n] = dict(jobs=len(jobs), gaps=hist, witnesses=witnesses)
        # Compare all seven singleton charts with simultaneous stacks.
        # This is a separate question from appending to an already joint map.
        configurations = []
        expanded = dict(zip(jobs, update, strict=True))
        for b in EXTRA:
            table = [[[], [], []]] + [flags(cached[s]) for s in stacks]
            table += [singles[b]] + [expanded[s, b] for s in stacks]
            for k, level in enumerate(zip(*table), 1):
                counts = detail([level[1 << i] for i in range(7)], level, len(r["loops"]))
                v = diagnose(counts)
                if v:
                    configurations.append(dict(extra=b, k=k, **v))
        result[n]["configurations"] = configurations
        if n != 3085553:
            continue
        # Freeze XI's five-row functional. Probe it on each new third chart
        # and after deleting each nonzero row of the two generating charts.
        source = {(b, i): v for b in (2, 10) for i, v in enumerate(obs[b]) if any(v)}
        terms = {(2, 16): -3, (2, 18): -1, (2, 19): 2, (10, 3): 1, (10, 4): 1}
        target = 1 << 45
        if [sum(a * source[k][j] for k, a in terms.items()) for j in range(46)] != [0] * 45 + [4]:
            raise ArithmeticError("identity")
        trials = []
        for drop in (None, *source):
            groups = [[v for k, v in source.items() if k != drop and k[0] == b] for b in (2, 10)]
            for b in (None, *EXTRA):
                maps = groups + ([raw[b]] if b else [])
                separate = basis(sum((flags(reduce_flags(x))[-1] for x in maps), []))
                predicted = drop not in terms and len(basis(separate + [target])) > len(separate)
                z = flags(reduce_flags(sum(maps, [])))[-1]
                gap = len(z) - len(separate)
                if predicted and (gap <= 0 or len(basis(z + [target])) != len(z)):
                    raise ArithmeticError("invalid prediction")
                trials.append([drop, b, predicted, gap])
        result[n]["prediction"] = trials
    return result
