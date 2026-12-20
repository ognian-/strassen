"""Price the first recommendation, retaining every missed improvement."""

from collections import defaultdict
from .common import get
from ..twentyfour.compiler import blocks
from ..twentyfour.steering import assess


def run(times, inputs):
    panel = get("compiler", inputs)
    out = {}
    lib = list(blocks())
    for rate in (1, 32):
        groups = defaultdict(lambda: defaultdict(list))
        masks = sorted({r[0] for r in panel["records"]})
        for m, i, j, k, h, a, n, r, lower, *v in panel["records"]:
            assert min(v) <= 32
            s = "early" if m in masks[:4] else "late"
            for name, key in (
                ("fixed_blocks", (m, i, j)),
                ("assignment", (m, lib[i][0] & lib[j][0], k)),
                ("left", (m, i, k)),
                ("all", m),
            ):
                groups[s + "/" + name][key].append(
                    [n * rate + r, h, a, -min(v), v[0] - min(v)]
                )
        for h, m, idx, axis, rows in panel["hosts"]:
            name = axis + ("/held" if h >= 27 else "/train")
            for j, (_, t, a, n, r, lower, *v) in enumerate(rows):
                q = [n * rate + r, t, a, -min(v), v[0] - min(v)]
                for label, key in [
                    ("all", (h, m)),
                    ("fixed_blocks", (h, m, j % 3)),
                    ("assignment", (h, m, j // 3)),
                ]:
                    groups[name + "/" + label][key].append(q)
        tab = {}
        for key, bucket in groups.items():
            bucket = list(bucket.items())
            table = {}
            for name, ids in [
                ("incidence", (0, 1, 2)),
                ("live", (0, 1, 2, 3, 4)),
                ("capacity", (0, 3, 1, 2, 4)),
            ]:
                table[name] = assess(
                    (a, [[r[i] for i in ids] for r in v]) for a, v in bucket
                )
            tab[key] = table
        out[rate] = tab
    return out
