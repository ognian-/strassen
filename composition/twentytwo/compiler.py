"""Three simultaneous four-term dots on every XIX core."""

import json
from collections import Counter, defaultdict
from fractions import Fraction
from functools import cache
from itertools import combinations, product

from ..twentyone.compiler import ARCHIVE, library, orient, output, p, quadruples


def menus():
    lib = list(quadruples())
    out = []
    for i in range(9):
        group = []
        for j, dot in enumerate(lib):
            keys = frozenset((p.embed(u, 0, i // 3), p.embed(orient(v), 1, i % 3)) for u, v in dot)
            needs = frozenset((a, w) for k in keys for a, w in enumerate(k) if w not in p.a.UNIT)
            assert len(keys) == 4
            group.append((j, keys, needs))
        out.append(group)
    return lib, out


def live(r):
    active = set(map(abs, r["outputs"]))
    peak = len(active)
    for j, (_, u, v) in reversed(list(enumerate(r["ops"], 19))):
        active.remove(j)
        active.update([abs(u), abs(v)])
        peak = max(peak, len(active))
    return peak


def run(times, inputs):
    panel = json.loads((ARCHIVE / "compiler.json").read_text())
    hosts, _ = library()
    lib, menu = menus()

    @cache
    def limit(mask, n):
        rows = panel["curves"][mask - 1]
        if n < min(r[0] for r in rows):
            return float("inf")
        return max(a + (q - n) * Fraction(lo) for q, a, lo, *_ in rows).__ceil__()

    counts = Counter()
    savings = Counter()
    strongest = {}
    challengers = []
    for h, host in enumerate(hosts):
        pos = {(orient(x), orient(y)): s for (x, y, w), s in zip(host, p.support(host))}
        # Products from distinct dots cannot coincide. A nonzero left
        # support fixes the row, and a nonzero right support fixes the column.
        tables = []
        for g in menu:
            table = defaultdict(list)
            for j, keys, needs in g:
                table[tuple(sorted(pos[x] for x in keys if x in pos))].append(j)
            tables.append(table)
        for core in range(1, 512):
            if core.bit_count() > 6:
                continue
            slots, rows = p.targets(host, core, [], [])
            fixed = {(a, w) for k in slots for a, w in enumerate(k) if w not in p.a.UNIT}
            distinct = len({orient(w) for w in rows if sum(map(abs, w)) > 1})
            mates = {}
            for i in p.indices(core ^ 511):
                t = defaultdict(list)
                for ks, js in tables[i].items():
                    t[sum(bool(x & core) for x in ks)].append(js)
                mates[i] = t
            for ids in combinations(mates, 3):
                counts["cores"] += 1
                mask = core | sum(1 << i for i in ids)
                best = sum(max(mates[i]) for i in ids)
                savings[best] += 1
                n = len(slots) + 12 - best
                lower = len(fixed) + distinct + n - mask.bit_count()
                if best not in strongest:
                    strongest[best] = [
                        h,
                        mask,
                        core,
                        [(i, mates[i][max(mates[i])][0][0]) for i in ids],
                    ]
                if lower >= limit(mask, n):
                    continue
                for hit in product(*(mates[i] for i in ids)):
                    q = len(slots) + 12 - sum(hit)
                    if lower + best - sum(hit) >= limit(mask, q):
                        continue
                    lists = [sum(mates[i][t], []) for i, t in zip(ids, hit)]
                    size = 1
                    for block in lists:
                        size *= len(block)
                    counts["after_bound"] += size
                    challengers.append((size, h, core, ids, hit, q))

    def realize(h, mask, core, path):
        r = p.program(hosts[h], mask, core, path, lib, output)
        slots, rows = p.targets(hosts[h], core, path, lib)
        # Count cancellation before adding equal signed cell coordinates.
        mass = sum(
            sum(map(abs, x)) * sum(map(abs, y)) * sum(map(abs, w)) for (x, y), w in slots.items()
        )
        assert len(slots) == r["products"] and (mass - 3 * mask.bit_count()) % 2 == 0
        return dict(host=h, peak=live(r), cancelled_pairs=(mass - 3 * mask.bit_count()) // 2, **r)

    programs = [realize(*strongest[t]) for t in sorted(strongest)]
    return dict(
        counts=dict(counts),
        savings=dict(savings),
        space=counts["cores"] * len(lib) ** 3,
        programs=programs,
        challengers=challengers,
    )
