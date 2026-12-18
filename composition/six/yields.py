"""Prespecified polynomial panels and structural EML costs."""

from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations
from math import gcd, isqrt
from time import perf_counter

from ..eml import Graph, bits
from ..ownership import union_all
from ..prime_search import (
    canonical,
    differences,
    eligible_masks,
    score,
    segmented,
    sieve,
    verify,
    walk,
)
from .walsh import build

CONSTANTS = tuple(range(1, 512, 2))
STARTS = (16, 48, 80)
LENGTH = 32
BUDGET = 16
SMALL = sieve(31)
METHODS = ("single", "pair", "spectral", "union")


def base(d, x):
    if d == 4:
        return x**4 + x
    if d == 5:
        return x**5 - x
    raise ValueError("unregistered family")


def timeit(t, name, f):
    start = perf_counter()
    v = f()
    t[name] += perf_counter() - start
    return v


def compare(rows, group):
    """Within exact marginal strata. Count wins, losses and ties on unequal yields."""
    bins = defaultdict(list)
    for r in rows:
        if r["divisor"] == 1:
            bins[r[group]].append(r)
    out = {}
    for method in METHODS[1:]:
        counts = Counter()
        for block in bins.values():
            for a, b in combinations(block, 2):
                diff = (a["hits"] - b["hits"]) * (a[method] - b[method])
                if a["hits"] != b["hits"]:
                    counts["win" if diff > 0 else "loss" if diff < 0 else "tie"] += 1
        out[method] = counts
    return out


def panel(d, start, prior, t):
    def setup():
        b = [base(d, x) for x in range(d + 1)]
        return {c: differences([x + c for x in b]) for c in CONSTANTS}

    coeffs = timeit(t, "coefficients", setup)
    if len(set(map(canonical, coeffs.values()))) != len(CONSTANTS):
        raise ArithmeticError("copies")
    div = timeit(t, "gcd", lambda: {c: gcd(*v) for c, v in coeffs.items()})
    xs = range(start, start + LENGTH)
    values = timeit(
        t, "all_values", lambda: {c: list(walk(v, start, LENGTH)) for c, v in coeffs.items()}
    )
    # Independent reference, sieving one short consecutive interval per x.
    oracle = {c: [] for c in CONSTANTS}
    for i, x in enumerate(xs):
        hits = segmented([base(d, x) + c for c in CONSTANTS])
        for j in hits:
            oracle[CONSTANTS[j]].append(i)
    for c, v in values.items():
        if v != [base(d, x) + c for x in xs] or min(v) <= max(div[c], max(SMALL)):
            raise ArithmeticError("unguarded or inexact panel")
    primes = sieve(isqrt(max(values[CONSTANTS[-1]])))
    good = [c for c in CONSTANTS if div[c] == 1]
    if any(oracle[c] for c in CONSTANTS if div[c] > 1):
        raise ArithmeticError("fixed divisor")

    def screens():
        # One residue per (x,p), then one lookup per (constant,p).
        tables = []
        for p in SMALL:
            table = [0] * p
            for i, x in enumerate(xs):
                table[-base(d, x) % p] |= 1 << i
            tables.append(table)
        return {c: tuple(table[c % len(table)] for table in tables) for c in good}

    masks = timeit(t, "mask_tables", screens)
    for c in good:
        if masks[c] != eligible_masks(values[c], SMALL):
            raise ArithmeticError("wrong mask")
    ranking = dict(
        raw=list(CONSTANTS), fixed=good, oracle=sorted(good, key=lambda c: -len(oracle[c]))
    )
    if prior:
        ranking["transfer"] = prior
    scores = {}
    for method in METHODS:

        def rank():
            scores[method] = {c: score(masks[c], method) for c in good}
            return sorted(good, key=lambda c: -scores[method][c])

        ranking[method] = timeit(t, method, rank)

    def confirm(constants, screened):
        checks = hits = skips = 0
        for c in constants:
            skip = union_all(masks[c]) if screened else 0
            found, cost = verify(values[c], primes, skip)
            if oracle[c] != found:
                raise ArithmeticError("reference mismatch")
            checks += cost
            skips += skip.bit_count()
            hits += len(found)
        return dict(hits=hits, divisions=checks, skipped=skips)

    full = timeit(t, "all_verify", lambda: confirm(CONSTANTS, False))
    selected = {}
    for method, order in ranking.items():
        chosen = order[:BUDGET]
        costs = timeit(t, method + "_verify", lambda: confirm(chosen, method in METHODS))
        selected[method] = dict(constants=chosen, **costs)
    rows = [
        dict(
            c=c,
            divisor=div[c],
            hits=len(oracle[c]),
            vector=tuple(map(int.bit_count, masks.get(c, ()))),
            **{m: s.get(c) for m, s in scores.items()},
        )
        for c in CONSTANTS
    ]

    # Post hoc sensitivity to a smaller prime cutoff. Preserve all labelled
    # marginals through 13 within a stratum, and compute every score there.
    def sensitivity():
        small = []
        for c in good:
            subset = masks[c][: len(sieve(13))]
            small.append(
                dict(
                    divisor=1,
                    hits=len(oracle[c]),
                    vector=tuple(map(int.bit_count, subset)),
                    **{m: score(subset, m) for m in METHODS[1:]},
                )
            )
        return compare(small, "vector")

    return dict(
        matched_through_13=timeit(t, "sensitivity", sensitivity),
        degree=d,
        start=start,
        fixed=Counter(div.values()),
        full=full,
        selected=selected,
        conditioned={g: compare(rows, g) for g in ("single", "vector")},
        scores=rows,
    ), ranking["union"][:BUDGET]


def arithmetic(d, start, cs):
    """Batch over the constants, sharing the base polynomial at a common x."""
    g = Graph()
    b = base(d, g.load("x"))
    roots = [(b + c).index for c in cs]
    raw = g.compare(roots)
    setup = Graph()
    initial = [base(d, setup.load("x" + str(i))) for i in range(d + 1)]
    seeds = []
    while initial:
        seeds.append(initial[0].index)
        initial = [v - u for u, v in zip(initial, initial[1:])]
    values = setup.run({"x" + str(i): start + i for i in range(d + 1)})
    state = [values[j] for j in seeds]
    step = Graph()
    x = [step.load(str(i)) for i in range(d + 1)]
    reads = [(x[0] + c).index for c in cs]
    updates = [(a + b).index for a, b in zip(x, x[1:])]
    peak = 0
    for i in range(LENGTH):
        result = g.run({"x": start + i})
        data = step.run(dict(zip(map(str, range(d + 1)), state)))
        values = [data[j] for j in reads]
        if values != [result[j] for j in roots] or values != [base(d, start + i) + c for c in cs]:
            raise ArithmeticError("stateful batch disagreement")
        peak = max(peak, max(map(bits, data)))
        if i + 1 < LENGTH:
            state[:-1] = [data[j] for j in updates]
    init, middle, last = setup.compare(seeds), step.compare(reads + updates), step.compare(reads)
    totals = {
        k: dict(
            repeated=LENGTH * raw[k]["shared"],
            state=init[k]["shared"] + (LENGTH - 1) * middle[k]["shared"] + last[k]["shared"],
        )
        for k in ("arithmetic", "eml")
    }
    return dict(
        raw=raw,
        init=init,
        step=middle,
        last=last,
        totals=totals,
        peak_bits=peak,
        host=dict(
            registers=d + 1,
            advances=LENGTH - 1,
            register_writes=d + 1 + d * (LENGTH - 1),
            input_positions=d + 1,
            outputs=LENGTH * len(cs),
        ),
    )


def transform(blocks):
    return lower_transform(build(blocks))


def lower_transform(p):
    """Track free signs to minimize explicit negations. Charge output signs here."""
    g = Graph()
    wires = [None] + [(g.load(str(i)), 1) for i in range(p.n)]

    def read(i):
        x, s = wires[abs(i)]
        return x, s if i > 0 else -s

    for i, j, k in p.ops:
        x, s = read(i)
        if k:
            wires.append((x * (Fraction(2) ** k), s))
        else:
            y, t = read(j)
            wires.append((x + y if s == t else x - y, s))
    roots = [(x if s > 0 else 0 - x).index for x, s in map(read, p.outputs)]
    for j in range(p.n):
        v = g.run({str(i): int(i == j) for i in range(p.n)})
        if [v[i] for i in roots] != [(-1) ** ((i & j).bit_count()) for i in range(p.n)]:
            raise ArithmeticError("wrong graph")
    return dict(
        g.compare(roots),
        scales=p.ledger()["scalings"],
        output_negations=sum(s < 0 for x, s in map(read, p.outputs)),
    )


def run(times):
    rows = []
    for d in (4, 5):
        prior = None
        for start in STARTS:
            t = Counter()
            data, prior = panel(d, start, prior, t)
            data["graphs"] = arithmetic(d, start, prior)
            rows.append(data)
            times[f"{d}-{start}"] = t
    return dict(
        length=LENGTH,
        budget=BUDGET,
        small=SMALL,
        panels=rows,
        walsh={
            name: transform((("butterfly", 1),) * 3 if name == "butterfly" else ((name, 3),))
            for name in ("butterfly", "integer", "half", "sussman", "ar")
        },
    )
