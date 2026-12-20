"""How often do the old strict sextuples survive an edit of their own support?"""

import json
from collections import Counter
from itertools import chain, combinations
from math import comb, prod
from pathlib import Path
from random import Random
from subprocess import check_output
from tempfile import TemporaryDirectory
from time import perf_counter

from ..campaign22 import ARCHIVE
from ..nine.matrix import build
from ..seventeen import digits as old
from ..twentytwo import digits as prev

SEED = 23061


def menus(n, pilot):
    words = [frozenset(w[0]) for w in pilot]
    common = sorted(set.intersection(*map(set, words)))
    mix = sorted(set.union(*map(set, words)))
    rest = [j for j in range(n) if j not in mix]
    core = []
    for k in (4, 5, 6):
        for v in combinations(mix, k):
            size = max(len(t.intersection(v)) for t in words)
            if size >= 4:
                core.append((v, size))
    held = set()
    pool = [j for j in range(n) if j not in common]
    rng = Random(SEED)
    while len(held) < 150000:
        held.add(tuple(sorted(rng.sample(pool, 6))))
    return common, rest, core, sorted(held)


def evaluate(weights, target, rest, core, held):
    if sum(sorted(map(len, weights), reverse=True)[:6]) > 160:
        raise ArithmeticError("pool")
    args = [f"{len(weights)} {target}"]
    for rows in weights:
        args.append(" ".join(map(str, [len(rows), *chain.from_iterable(rows)])))
    args.extend([" ".join(map(str, [len(rest), *rest])), str(len(core))])
    args.extend(" ".join(map(str, [len(v), *v])) for v, _ in core)
    args.append(str(len(held)))
    args.extend(" ".join(map(str, v)) for v in held)
    with TemporaryDirectory(prefix="xxiii-digits-") as tmp:
        result = check_output(
            [build(tmp, "digits", Path(__file__).parent)], input=("\n".join(args) + "\n").encode()
        )
    return result


def census(data, pilot, witnesses):
    weights, first, target, limit, runs = data
    counts = list(weights.values())
    first = list(first.values())
    common, rest, core, held = menus(len(weights), pilot)
    result = evaluate(weights, target, rest, core, held)
    prior = json.loads((ARCHIVE / "digits.json").read_text())["menu"]
    oldtest = set(prev.samples()[2])
    seen = set(prior)
    stats = Counter()
    qty = Counter()
    overlap = Counter()
    examples = {}
    successes = {}
    off = 0

    def tally(w, kind, used, code):
        nonlocal off
        off += 1
        t, v = divmod(code - 1, 4)
        key = (kind, used, t + 1, v + 1)
        stats[key] += 1
        mul = prod(counts[i] for i in w)
        qty[key] += mul
        if key not in examples or v < t:
            y = tuple(sorted(w))
            examples.setdefault(key, y)
            if v < t:
                successes[y] = y
        if seen.issuperset(w) or (100 not in w and tuple(sorted(w)) in oldtest):
            overlap[kind] += 1
            overlap[kind + "-mass"] += mul

    for v, size in core:
        used = sum(j in v for j in common)
        if used == 0:
            raise ArithmeticError("strata")
        kind = ("old", "one", "two")[6 - size]
        for t in combinations(rest, 6 - len(v)):
            tally(v + t, kind, used, result[off])
    for w in held:
        tally(w, "sample", 0, result[off])
    if off != len(result):
        raise ArithmeticError("coverage")
    controls = prev.verify(examples, first, witnesses)
    for (_, _, t, v), (_, _, a) in zip(examples, controls, strict=True):
        if (t, v) != (min(a[1:]), a[0]):
            raise ArithmeticError("examples")
    strict = validate_strict(successes, first, witnesses)
    if any(v[0] >= min(v[1:]) for _, _, v in strict):
        raise ArithmeticError("strict")
    if any(w not in strict for w in pilot):
        raise ArithmeticError("pilot")
    actual = comb(limit - 1, 6)
    return dict(
        common=common,
        seed=SEED,
        core=len(core),
        sample=len(held),
        overlap=dict(overlap),
        distinct=comb(len(weights), 6),
        tested=off,
        remaining=comb(len(weights), 6) - off,
        actual=actual,
        repeated=actual - prev.mass(counts),
        tested_mass=sum(qty.values()),
        remaining_mass=prev.mass(counts) - sum(qty.values()),
        strict=strict,
        examples=controls,
        transitions=[[*k, stats[k], qty[k]] for k in sorted(stats)],
    )


def restrictions(pilot, witnesses):
    chart = json.loads((old.XII / "digits.json").read_text())["3085553"]["components"]
    groups = json.loads((old.XIII / "digits.json").read_text())[0]["groups"]
    accepted = Counter()
    hist = Counter()
    records = []
    rows = {}
    seen = {}
    visits = []
    for g, (loops, f) in zip(groups, witnesses, strict=True):
        cols = {(z, a): j for j, (_, a, z, b, _) in enumerate(loops)}
        bases = sorted({b for _, bs, _ in pilot for b in bs} | set(old.u.BASES))
        original = {b: old.u.observe(loops, b) for b in bases}
        for path in g["paths"]:
            removed = path["pair"]
            if old.x.rebase(g["centre"], chart, removed) != loops:
                raise ArithmeticError("substitution")
            route = []
            for j, *_ in path["trials"]:
                after = old.x.rebase(g["centre"], chart, [*removed, j])
                use = [(cols.get((z, a), -1), cols.get((z, b), -1)) for _, a, z, b, _ in after]

                def pull(row):
                    return tuple(
                        (row[i] if i >= 0 else 0) - (row[k] if k >= 0 else 0) for i, k in use
                    )

                h = old.u.parity(pull([(f >> i) & 1 for i in range(len(loops))]))
                key = (tuple(map(tuple, after)), h)
                if key not in seen:
                    matrix = {b: old.u.observe(after, b) for b in bases}
                    for b in bases:
                        if matrix[b] != [v for r in original[b] if any(v := pull(r))]:
                            raise ArithmeticError("signed change")

                    def value(bs):
                        if bs not in rows:
                            rows[bs] = old.arrival(
                                [r for b in (*old.u.BASES, *bs) for r in matrix[b]], h
                            )
                        return rows[bs]

                    rows = {}
                    output = []
                    for _, bs, _ in pilot:
                        output.append([value(tuple(bs)), *map(value, combinations(bs, 5))])
                    seen[key] = len(records)
                    records.append([removed, j, h, value(()), output])
                ix = seen[key]
                route.append([j, ix])
                for i, v in enumerate(records[ix][-1]):
                    hist[i, min(v[1:]), v[0]] += 1
                    if v[0] < min(v[1:]):
                        accepted[i] += 1
            visits.append([removed, route])
    return dict(
        visits=visits,
        records=records,
        successes=[accepted[i] for i in range(len(pilot))],
        transitions=[[*k, v] for k, v in sorted(hist.items())],
    )


def run(times, inputs):
    z = perf_counter()
    pilot = json.loads((ARCHIVE / "digits.json").read_text())["strict"]
    witnesses = list(old.controls())
    data = old.quotient(*witnesses[0])
    other = old.quotient(*witnesses[1])
    if data != other or list(data[0]) != list(other[0]):
        raise ArithmeticError("quotients")
    menu = census(data, pilot, witnesses)
    parity = parity_supports(data, menu, witnesses)
    times["search"] = perf_counter() - z
    z = perf_counter()
    edits = restrictions(pilot, witnesses)
    times["edits"] = perf_counter() - z
    return dict(menu=menu, edits=edits, parity=parity)


def parity_supports(data, menu, witnesses):
    """Independent follow-up. Every first-depth minimal support yields a six-vector XOR."""
    from collections import defaultdict

    weights, first, target, *_ = data
    groups = defaultdict(list)
    for i, group in enumerate(weights):
        values = {0}
        for v in old.basis(old.u.parity(r) for r in group):
            values.update([v ^ x for x in values])
        if target not in values and len(values) > 1:
            groups[tuple(sorted(values - {0}))].append(i)
    args = [f"{len(groups)} {target}"]
    for space in groups:
        args.append(" ".join(map(str, [len(space), *space])))
    with TemporaryDirectory(prefix="xxiii-digits-") as tmp:
        result = check_output(
            [build(tmp, "parity", Path(__file__).parent)], input="\n".join(args), text=True
        )
    stats, *wins = [list(map(int, r.split())) for r in result.splitlines()]
    members = list(groups.values())
    reverse = {i: j for j, g in enumerate(members) for i in g}
    common = menu["common"]
    winner = set(map(tuple, wins))
    firsts = list(first.values())
    mass = list(weights.values())
    classes = Counter()
    bases = Counter()
    representatives = {}
    for w in wins:
        # Distinguish the three exact labels even when a parity space has aliases.
        parts = {0: (1, 1, ())}
        for j in w:
            new = {}
            for i in members[j]:
                bit = 1 << common.index(i) if i in common else 0
                for m, (x, y, word) in parts.items():
                    a, b, _ = new.get(m | bit, (0, 0, None))
                    new[m | bit] = (a + x, b + y * mass[i], word + (i,))
            parts = new
        for m, (x, y, word) in parts.items():
            classes[m] += x
            bases[m] += y
            representatives.setdefault(m, tuple(sorted(word)))
    examples = prev.verify(representatives, firsts, witnesses)
    if any(v[0] != 1 or min(v[1:]) == 1 for _, _, v in examples):
        raise ArithmeticError("parity winner")
    for w, _, values in menu["strict"]:
        if values[0] == 1 and tuple(sorted(reverse[i] for i in w)) not in winner:
            raise ArithmeticError("missed winner")
    return dict(
        groups=members,
        stats=stats,
        spaces=len(wins),
        examples=examples,
        classes=sum(classes.values()),
        mass=sum(bases.values()),
        masks=[[m, classes[m], bases[m]] for m in sorted(classes)],
    )


def validate_strict(successes, first, witnesses):
    """Bit-plane replay on the complete unquotiented columns, modulo eight."""
    records = []
    for loops, f in witnesses:

        def packed(b):
            return [
                tuple(old.u.parity([t >> s for t in r]) for s in range(3))
                for r in old.u.observe(loops, b)
            ]

        axes = [packed(b) for b in first]
        common = [r for b in old.u.BASES for r in packed(b)]
        memo = {}

        def solve(w):
            target = f
            piv = {}
            rows = common + [r for i in w for r in axes[i]]
            for d in range(1, 4):
                later = []
                for x, y, z in rows:
                    while x:
                        j = x.bit_length()
                        if j not in piv:
                            piv[j] = x, y, z
                            break
                        a, b, c = piv[j]
                        borrow = ~x & a
                        z ^= c ^ ((~y & b) | (borrow & ~(y ^ b)))
                        y ^= b ^ borrow
                        x ^= a
                    if x == 0 and (y or z):
                        later.append((y, z, 0))
                while target and target.bit_length() in piv:
                    target ^= piv[target.bit_length()][0]
                if not target:
                    return d
                rows = later
            return 4

        def value(w):
            if w not in memo:
                memo[w] = solve(w)
            return memo[w]

        records.append(
            [
                [list(w), [first[i] for i in w], [value(w), *map(value, combinations(w, 5))]]
                for w in successes
            ]
        )
    if records[0] != records[1]:
        raise ArithmeticError("strict replay")
    return records[0]
