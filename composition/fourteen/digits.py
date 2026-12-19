"""Move the two mod-sixteen witnesses across different sections of each route graph."""

import json
from random import Random
from time import perf_counter

from ..campaign12 import ARCHIVE as XII
from ..campaign13 import ARCHIVE as XIII
from ..geometry import indices
from ..twelve import digits as x
from ..twelve import union as u


def sections(groups):
    yield "original", groups, set()
    for z, group in groups.items():
        for j in group:
            yield "other", groups, {j}
        for j in group[1:]:
            yield "root", {**groups, z: [j] + [i for i in group if i != j]}, set()
    rng = Random(1416)
    for _ in range(32):
        yield (
            "mixed",
            {z: rng.sample(g, len(g)) for z, g in groups.items()},
            {j for g in groups.values() for j in g if rng.randrange(2)},
        )


def check(n, names, g, tiles):
    groups = {}
    for i, (z, *_) in enumerate(names):
        if i not in g["deleted"]:
            groups.setdefault(z, []).append(i)
    groups = {z: q for z, q in groups.items() if len(q) > 1}

    def pairs(d):
        return [(i, q[0]) for q in d.values() for i in q[1:]]

    old = pairs(groups)
    index = {j: i for i, (j, _) in enumerate(old)}
    first = x.rebase(n, names, g["deleted"])
    reference = {b: u.observe(first, b) for b in u.BASES}
    cert = g["local"]
    out = []
    for kind, order, alt in sections(groups):
        loops = []
        new = pairs(order)
        for a, b in new:
            loops.append([n, names[a][1 + (a in alt)], names[a][0], names[b][1 + (b in alt)], n])
        if kind == "original" and first != loops:
            raise ArithmeticError("section")
        rows = {}
        for base in u.BASES:
            raw = u.observe(loops, base)
            for j, (row, r) in enumerate(zip(raw, reference[base], strict=True)):
                values = {a: r[i] for a, i in index.items()}
                if row != tuple(values.get(a, 0) - values.get(b, 0) for a, b in new):
                    raise ArithmeticError("column map")
                rows[base, j] = row
        flags = u.flags(u.reduce_flags(list(rows.values()), depth=4))
        if list(map(len, flags)) != cert["dimensions"]:
            raise ArithmeticError("layers")
        selected = [rows[tuple(k)] for k in cert["rows"]]
        total = [
            sum(a * v for a, v in zip(cert["dual"], col, strict=True)) for col in zip(*selected)
        ]
        if any(v % 8 for v in total):
            raise ArithmeticError("dual")
        f = u.parity(v // 8 for v in total)
        mask = {a: 1 << i for i, (a, _) in enumerate(new)}
        h = 0
        for i in indices(cert["direction"]):
            a, b = old[i]
            h ^= mask.get(a, 0) ^ mask.get(b, 0)

        def detects(y):
            return not any((y & v).bit_count() % 2 for v in flags[2]) and bool(
                (y & f).bit_count() % 2
            )

        if not detects(h):
            raise ArithmeticError("test direction")
        marks = []
        for label, s in (("near", 1), ("far", -1)):
            m = x.xi.marking(
                dict(loops=loops, rank=24),
                label,
                lambda n, a, z, b: (s * abs(n - z), z, a, b),
                tiles,
            )
            marks.append(m["killed_rank"])
        out.append([kind, f, h, detects(cert["direction"]), *marks])
    return dict(deleted=g["deleted"], width=len(old), checks=out)


def run(times, inputs):
    panel = json.loads((XII / "digits.json").read_text())
    tiles = json.loads((x.xi.x.SEVEN / "geometry.json").read_text())["rotations"]["relations"][
        "tiles"
    ]
    out = []
    for block in json.loads((XIII / "digits.json").read_text()):
        n = block["centre"]
        for g in block["groups"]:
            t = perf_counter()
            out.append(check(n, panel[str(n)]["components"], g, tiles))
            times[str(g["deleted"])] = perf_counter() - t
    return out
