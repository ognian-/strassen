"""Combine exact patch cardinalities across source groups. Audit a four-patch saving."""

import json
from collections import Counter
from math import prod

from ._components import pieces
from ._rdic import Catalogue, Trial, merge, paint


def row(t):
    f = t["profile"]
    assert t["sum"] == sum(z[0] for z in f if z)
    b, j, c, _ = t["best"]
    assert (b, j, c) == min((z[1], j, z[2]) for j, z in enumerate(f) if z)
    assert b <= 0
    count = sum(z[2] for z in f if z and z[1] == b)
    keep = [0]
    for z in f[1:]:
        keep.append(min(keep[-1], z[1] if z else 0))
    return t["sum"], count, b, j, c, keep


def run(times, inputs):
    panel = json.loads((inputs / "patchclosure.json").read_text())
    lines = []
    dims = [0] * 5
    prices = Counter()
    for g in panel["groups"]:
        cases = g["settings"]
        assert len(cases) == 1 << len(g["group"])
        for i, k in enumerate(g["dimensions"]):
            dims[i] += k
        for (k, a), n in g["spectrum"]:
            prices[k, a] += n
        special = g["group"][0] == 10854
        assert all(not x["hidden"] for x in cases)
        rows = [row(t) for t in cases]
        assert special or all(not a[2] for a in rows)
        curves = []
        if special:
            for t, (_, count, b, j, c, f) in zip(cases, rows):
                assert f[j:] == [b] * (len(f) - j)
                curves.append([t["marked"], [-x for x in f[: j + 1]], c, count])

        def summarize(j, rows=rows):
            s = [t[j] for t in rows]
            return [min(s), max(s), sum(s)]

        lines.append([g["group"], summarize(0), summarize(1), summarize(4), curves])
    assert sum(len(t[0]) for t in lines) == 27
    global_counts = []
    for j in (1, 2, 3):
        lo, hi, both = [prod(a[j][u] for a in lines) for u in range(3)]
        global_counts.append([lo, hi, both << 234])
    signs = Counter()
    for _, _, _, _, curves in lines:
        for _, price, count, _ in curves:
            signs[price[-1], len(price) - 1] += 1 << 258
    # Map the original minimum local word into the full labelled problem.
    mask = (10854,)
    t = next(
        t for g in panel["groups"] for t in g["settings"] if t["marked"] == list(mask)
    )
    paint.cache_clear()
    src = Catalogue(times)
    sub = next(s for s, g, *_ in pieces(src) if mask[0] in g)
    local = Trial(sub, mask)
    V = Trial(src, mask)
    selected = [V.trials.index(local.trials[j]) for j in t["best"][-1]]
    width = len(merge(src.keys, mask))
    probe = []
    for u in ([], selected):
        record = src.audit(mask, V, u)
        w, b = V.evaluate(u, require_same=True)
        assert record == [width + w, b]
        probe.append(record)
    assert probe[0][0] == probe[1][0] and probe[1][1] - probe[0][1] == t["best"][0]
    return {
        "columns": "group legal optimal fewest_optimal positive_curves",
        "summary": "minimum maximum sum_across_markings",
        "curves": "marked savings_to_first_optimum multiplicity_there all_optima",
        "lines": lines,
        "global": global_counts,
        "regimes": sorted(signs.items()),
        "size": dims,
        "prices": sorted(prices.items()),
        "audit": {"marked": mask, "patches": selected, "graphs": probe},
    }
