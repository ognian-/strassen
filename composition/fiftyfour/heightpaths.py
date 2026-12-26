"""Reach the proved optimal height by common intact and local label updates."""

from collections import Counter

from ..fortyseven.common import get
from ._heightpaths import interleave, rigid
from ._heights import compress, expand
from ._paired import check, height, sampled


def run(times, inputs):
    S = get("signheight", inputs)
    stats = Counter()
    records = []
    for (c, G, L, R), t in zip(sampled(), S["records"], strict=True):
        if "list" in t:
            F = expand(t["list"], len(c))
            path = interleave(c, F)
            simple = rigid(c, L, 1) is not None
            row = {"path": path, "restricted": simple}
        else:
            F, path = rigid(c, L, 2)
            simple = True
            row = {"list": compress(F), "path": path}
        check(c, F, G)
        stats[len(c), height(F), int(simple)] += 1
        records.append(row)
    return {"by_pairs": [[*k, n] for k, n in sorted(stats.items())], "records": records}
