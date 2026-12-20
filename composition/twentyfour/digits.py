"""Complete first-depth projection census and a second-depth minimal-support search."""

import json
from collections import Counter, defaultdict
from itertools import chain, combinations
from math import prod
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory
from time import perf_counter

from ..campaign23 import ARCHIVE
from ..nine.matrix import build
from ..seventeen import digits as old
from ..twelve import union as u
from ..twentythree.union import projection

N = 3085553


def project(loops):
    # Unit quotient in precisely XVII's pivot order. Retain the actual row
    # operations on each kernel direction, not just its reduction mod two.
    rows = [r for b in u.BASES for r in u.observe(loops, b)]
    free = list(range(len(loops)))
    piv = []
    while True:
        t = next(((r, i) for r in rows for i in free if r[i] % 2), None)
        if not t:
            break
        row, i = t
        v = [x * pow(row[i], -1, 8) % 8 for x in row]
        piv.append((i, v))
        free.remove(i)
        rows = [[(a - r[i] * b) % 8 for a, b in zip(r, v)] for r in rows]
    if any(any(r) for r in rows) or len(free) != 21:
        raise ArithmeticError("unit quotient")

    def reduce(v):
        for i, r in piv:
            if v[i] % 8:
                v = [(a - v[i] * b) % 8 for a, b in zip(v, r)]
        return tuple(v[i] % 8 for i in free)

    return reduce


def unpack(mask, n):
    return [(mask >> j) & 1 for j in range(n)]


def histories():
    records = json.loads((ARCHIVE / "digits.json").read_text())["edits"]
    names = json.loads((old.XII / "digits.json").read_text())[str(N)]["components"]
    weights = Counter(k for pair, route in records["visits"] for j, k in route)
    known = {}
    for group, (loops, f) in zip(
        json.loads((old.XIII / "digits.json").read_text())[0]["groups"], old.controls()
    ):
        known[tuple(group["deleted"])] = (loops, f, project(loops))
    for k, (pair, j, h, _, _) in enumerate(records["records"]):
        loops, f, reduce = known[tuple(pair)]
        after = old.x.rebase(N, names, [*pair, j])
        if len(loops) == len(after):
            assert loops == after and f == h
            q = 0
        else:
            q, carry = projection(loops, after)
            if u.parity(carry(unpack(f, len(loops)))) != h:
                raise ArithmeticError("functional")
        yield k, weights[k], pair, j, loops, after, h, q, reduce(unpack(q, len(loops)))


def parity(exe, data, q):
    weights, _, target, *_ = data
    counts = list(weights.values())

    def change(a):
        return min(a, a ^ q)

    f = change(target)
    spaces = defaultdict(list)
    for i, group in enumerate(weights):
        values = {0}
        for v in u.basis(change(u.parity(r)) for r in group):
            values.update([v ^ x for x in values])
        if f not in values and len(values) > 1:
            spaces[tuple(sorted(values - {0}))].append(i)
    args = [f"{len(spaces)} {f}"]
    for s in spaces:
        args.append(" ".join(map(str, [len(s), *s])))
    raw = check_output([exe], input="\n".join(args), text=True)
    stats, *wins = [tuple(map(int, r.split())) for r in raw.splitlines()]
    labels = list(spaces.values())
    mass = [sum(counts[i] for i in a) for a in labels]
    sample = [labels[i][0] for i in wins[0]] if wins else None
    return (
        dict(
            q=q,
            classes=sum(prod(len(labels[i]) for i in w) for w in wins),
            mass=sum(prod(mass[i] for i in w) for w in wins),
            census=stats,
            spaces=len(wins),
            groups=len(spaces),
            example=sorted(sample) if sample else [],
        ),
        labels,
        set(wins),
    )


def second(exe, data, queries):
    weights, first, target, *_ = data

    def bits(r):
        return [u.parity(r), u.parity([t >> 1 for t in r])]

    args = [f"{len(weights)} {target} {len(queries)}"]
    for block in weights:
        args.append(" ".join(map(str, [len(block), *chain.from_iterable(map(bits, block))])))
    args.extend(" ".join(map(str, v)) for v in queries)
    raw = check_output([exe], input="\n".join(args), text=True)
    rows = []
    for q, r in zip(queries, raw.splitlines(), strict=True):
        status, eligible, *rest = map(int, r.split())
        rows.append(dict(q=q, status=status, eligible=eligible, visited=rest[:6], example=rest[6:]))
    return rows


def replay(loops, h, classes, bases):
    if not classes:
        return []
    words = [bases[i] for i in classes]
    matrix = {b: u.observe(loops, b) for b in (*u.BASES, *words)}
    original = u.reduce_flags([row for b in u.BASES for row in matrix[b]])

    def value(sub):
        flags = u.flags(u.reduce_flags([row for b in sub for row in matrix[b]], original))
        return next((d for d, s in enumerate(flags, 1) if len(u.basis(s + [h])) == len(s)), 4)

    return [words, [value(words), *map(value, combinations(words, 5))]]


def run(times, inputs):
    started = perf_counter()
    trials = list(histories())
    data = old.quotient(*next(old.controls()))
    weights, first, target, *_ = data
    bases = list(first.values())
    multiplicity = list(weights.values())
    qs = sorted({u.parity(v[-1]) for v in trials})
    two = sorted({(u.parity(v[-1]), u.parity([x >> 1 for x in v[-1]])) for v in trials})
    times["setup"] = perf_counter() - started
    with TemporaryDirectory(prefix="xxiv-digits-") as tmp:
        started = perf_counter()
        program = build(tmp, "parity", Path(__file__).parent.parent / "twentythree")
        panels = []
        for q in qs:
            row, labels, wins = parity(program, data, q)
            if not q:
                groups = labels
                original = wins
                sizes = [len(g) for g in groups]
                mass = [sum(multiplicity[i] for i in g) for g in groups]
                if row["classes"] != 11541658 or row["mass"] != 37947692567:
                    raise ArithmeticError("XXIII")
            # Project every old winning space to measure real survival.
            index = {i: j for j, g in enumerate(labels) for i in g}
            reindex = []
            for g in groups:
                k = {index.get(i, -1) for i in g}
                if len(k) != 1:
                    raise ArithmeticError("projection splits")
                reindex.append(k.pop())
            survivors = [w for w in original if tuple(sorted(reindex[i] for i in w)) in wins]
            row["kept"] = sum(prod(sizes[i] for i in w) for w in survivors)
            row["kept_mass"] = sum(prod(mass[i] for i in w) for w in survivors)
            panels.append(row)
        times["parity"] = perf_counter() - started
        started = perf_counter()
        deeper = second(build(tmp, "digits", Path(__file__).parent), data, two)
        times["second"] = perf_counter() - started
    started = perf_counter()
    records = []
    for k, visits, pair, j, before, after, h, q, v in trials:
        a = qs.index(u.parity(v))
        b = two.index((u.parity(v), u.parity([t >> 1 for t in v])))
        checks = []
        for d, query in enumerate((panels[a], deeper[b]), 1):
            t = replay(after, h, query["example"], bases)
            if t and (t[1][0] != d or min(t[1][1:]) <= d):
                raise ArithmeticError("actual loops")
            checks.append(t)
        records.append([k, visits, pair, j, h, q, a, b, *checks])
    times["verify"] = perf_counter() - started
    return dict(parity=panels, second=deeper, records=records, cap=5000000)
