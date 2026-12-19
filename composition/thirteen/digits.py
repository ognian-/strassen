"""One more deletion, and small labelled certificates at modulus sixteen."""

import json
from itertools import combinations
from time import perf_counter
from ..campaign12 import ARCHIVE
from ..twelve import digits as x, union as u
from ..geometry import basis


def localize(loops):
    rows = {(b, j): r for b in u.BASES for j, r in enumerate(u.observe(loops, b))}
    width = len(loops)
    levels, full = u.layers(list(rows.values()), width, 4)
    previous = levels[2]

    def new(keys):
        return len(
            basis(previous + u.flags(u.reduce_flags([rows[k] for k in keys], depth=4))[3])
        ) > len(previous)

    # Require detection modulo the FULL mod-eight space, including
    # rows that have been dropped from the new certificate.
    def shrink(order):
        live = list(rows)
        for k in order:
            sub = [i for i in live if i != k]
            if new(sub):
                live = sub
        return live

    keys = min((shrink(order) for order in (list(rows), list(reversed(rows)))), key=len)
    if not new(keys) or any(new([i for i in keys if i != k]) for k in keys):
        raise ArithmeticError("minimal support")
    _, short = u.layers([rows[i] for i in keys], width, 4)
    w = next(
        c for c in short if c["k"] == 4 and len(basis(previous + [c["functional"]])) > len(previous)
    )
    h = next(
        c["direction"]
        for c in full
        if c["k"] == 4 and (c["direction"] & w["functional"]).bit_count() % 2
    )
    if any((v & h).bit_count() % 2 for v in previous):
        raise ArithmeticError("direction")
    return dict(
        rows=keys,
        dual=w["dual"],
        functional=w["functional"],
        direction=h,
        dimensions=list(map(len, levels)),
    )


def run(times, inputs):
    panel = json.loads((ARCHIVE / "digits.json").read_text())
    tiles = json.loads((x.xi.x.SEVEN / "geometry.json").read_text())["rotations"]["relations"][
        "tiles"
    ]
    out = []
    for n, r in panel.items():
        t = perf_counter()
        names = r["components"]
        ids = range(len(names))
        groups = {}
        cache = {}
        for d, info in zip(combinations(ids, 2), r["pairs"], strict=True):
            if 8 not in info[2]:
                continue
            loops = x.rebase(int(n), names, d)
            key = tuple(map(tuple, loops))
            if key not in groups:
                groups[key] = dict(
                    centre=int(n),
                    deleted=d,
                    paths=[],
                    local=localize(loops),
                    marks=x.compare(int(n), names, d, tiles),
                )
            trials = []
            for j in ids:
                if j in d:
                    continue
                q = x.rebase(int(n), names, (*d, j))
                sk = tuple(map(tuple, q))
                if sk not in cache:
                    cols = x.columns(q)
                    summary = x.xi.summary(cols)
                    matrix = [v for v in zip(*cols) if any(v)]
                    ranks = [x.modular_rank(matrix, p) for p in (2, 3, 5)]
                    if ranks != [
                        summary[1] - sum(a % p == 0 for a in summary[2]) for p in (2, 3, 5)
                    ]:
                        raise ArithmeticError("rank control")
                    cache[sk] = summary
                trials.append([j, *cache[sk]])
            groups[key]["paths"].append(dict(pair=d, trials=trials))
        if groups:
            out.append(dict(centre=int(n), distinct=len(cache), groups=list(groups.values())))
            times[n] = perf_counter() - t
    return out
