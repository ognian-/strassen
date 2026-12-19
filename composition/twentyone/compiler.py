"""Overcomplete four-product dots with ternary factors and shared slots."""

import json
from collections import Counter, defaultdict
from fractions import Fraction
from functools import cache
from itertools import combinations, product

from ..campaign19 import ARCHIVE
from ..nineteen.compiler import library, orient, output
from ..nineteen.compiler import prev as p


def quadruples():
    names = sorted({orient(v) for v in product((-1, 0, 1), repeat=3) if any(v)})
    pairs = [(u, tuple(s * x for x in v)) for u, v, s in product(names, names, (-1, 1))]
    matrices = [tuple(x * y for x in u for y in v) for u, v in pairs]
    groups = defaultdict(list)
    for i, j in combinations(range(len(pairs)), 2):
        if i // 2 != j // 2:
            groups[tuple(a + b for a, b in zip(matrices[i], matrices[j]))].append((i, j))
    for mat, first in groups.items():
        second = groups.get(tuple(int(k % 4 == 0) - x for k, x in enumerate(mat)), ())
        for i, j in first:
            for k, l in second:
                if j // 2 < k // 2:
                    yield [pairs[m] for m in (i, j, k, l)]


def run(times, inputs):
    panel = json.loads((ARCHIVE / "compiler.json").read_text())
    hosts, _ = library()
    lib = list(p.a.bases())
    first = len(lib)
    lib.extend(quadruples())
    menus = []
    for i in range(9):
        choices = []
        for j, dot in enumerate(lib):
            keys = frozenset((p.embed(u, 0, i // 3), p.embed(orient(v), 1, i % 3)) for u, v in dot)
            assert len(keys) == len(dot)
            needs = frozenset((a, w) for k in keys for a, w in enumerate(k) if w not in p.a.UNIT)
            choices.append((j, keys, needs))
        menus.append(choices)

    @cache
    def limit(mask, n):
        rows = panel["curves"][mask - 1]
        if n < min(v[0] for v in rows):
            return float("inf")
        return max(add + (q - n) * Fraction(lo) for q, add, lo, *_ in rows).__ceil__()

    counts = Counter()
    winners = {}
    best = None

    @cache
    def stage(rows):
        return len(output(rows)["gates"])

    def test(h, core, mask, choices):
        nonlocal best
        slots, rows = p.targets(hosts[h], core, [], [])
        fixed = {(axis, v) for k in slots for axis, v in enumerate(k) if v not in p.a.UNIT}
        lower = len({orient(w) for w in rows if sum(map(abs, w)) > 1})
        kind = "single" if len(choices) == 1 else "double"
        counts[kind + "_cores"] += 1
        for seq in product(*choices):
            n = len(slots) + sum(t for t, opts in seq)
            size = 1
            for t, opts in seq:
                size *= len(opts)
            counts[kind] += size
            cost = n - mask.bit_count() + lower
            bound = limit(mask, n)
            if cost + len(fixed) >= bound:
                continue
            counts[kind + "_open"] += size
            for item in product(*(opts for t, opts in seq)):
                demand = fixed.union(*(need for j, need in item))
                if cost + len(demand) >= bound:
                    continue
                path = tuple((i, j) for i, (j, _) in zip(p.indices(mask ^ core), item, strict=True))
                _, full = p.targets(hosts[h], core, path, lib)
                assert len(full) == n
                floor = (
                    n - mask.bit_count() + len({orient(w) for w in full if sum(map(abs, w)) > 1})
                )
                if floor + len(demand) >= bound:
                    continue
                counts[kind + "_synth"] += 1
                add = stage(full) + sum(
                    p.prepare(axis, tuple(sorted(v for a, v in demand if a == axis)))["cost"]
                    for axis in range(2)
                )
                if any(j >= first for _, j in path):
                    rec = (add - bound, n, h, mask, core, path)
                    best = min(best, rec) if best else rec
                if add < bound:
                    key = mask, n
                    winners[key] = min(winners.get(key, (float("inf"),)), (add, h, core, path))

    hit = Counter()
    for h, host in enumerate(hosts):
        names = [(orient(u), orient(v)) for u, v, w in host]
        assert len(set(names)) == len(names)
        supports = p.support(host)
        for i, menu in enumerate(menus):
            sets = defaultdict(list)
            for j, keys, need in menu[first:]:
                uses = tuple(supports[names.index(k)] for k in sorted(keys) if k in names)
                sets[uses].append((j, need))
                hit[len(uses)] += 1
            for core in range(1, 512):
                if core >> i & 1:
                    continue
                choices = defaultdict(list)
                for uses, opts in sets.items():
                    choices[4 - sum(bool(core & s) for s in uses)].extend(opts)
                test(h, core, core | 1 << i, [choices.items()])
    examples = []
    for r in [*panel["programs"], panel["example"]]:
        h, core, mask = r["host"], r["core"], r["mask"]
        if (core ^ mask).bit_count() != 2:
            continue
        slots, _ = p.targets(hosts[h], core, [], [])
        choices = []
        for i in p.indices(core ^ mask):
            group = defaultdict(list)
            for j, keys, need in menus[i]:
                group[len(keys - slots.keys())].append((j, need))
            choices.append(group.items())
        test(h, core, mask, choices)
        examples.append([h, mask, core])

    def replay(h, mask, core, path):
        return dict(host=h, **p.program(hosts[h], mask, core, path, lib, output))

    if best:
        _, n, h, mask, core, path = best
    else:
        h, mask, core, path = 14, 511, 431, [(4, first), (6, 20)]
    sample = replay(h, mask, core, path)
    wins = [replay(h, m, c, t) for (m, n), (a, h, c, t) in sorted(winners.items())]
    return dict(
        bases=first,
        four=len(lib) - first,
        hits=sorted(hit.items()),
        counts=counts,
        examples=examples,
        program=sample,
        wins=wins,
    )
