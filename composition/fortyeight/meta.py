"""Price a reusable slice certificate and two paid checkpoints."""

from itertools import combinations

from ..fortyfive.meta import run as measure
from ..fortyseven.common import get, past
from ..fortysix.boxes import basis


def run(times, inputs):
    from collections import Counter

    base = past(45, "boxes4")
    target = set(base["singletons"] + base["corrections"])
    counts = Counter()
    seen = set()
    for d in range(4):
        for errors in combinations(range(64), d):
            for k in range(3):
                r = [0] * 4
                for z in target.symmetric_difference(errors):
                    a = ((z >> 2 * k) | (z << (6 - 2 * k))) & 63
                    r[a & 3] ^= 1 << (a >> 2)
                S = basis(r)
                if len(S) != 16:
                    continue
                # Four boxes must be a basis of this slice space.
                terms = [
                    x
                    for x in S
                    if x and len({x >> j & 15 for j in range(0, 16, 4)} - {0}) == 1
                ]
                counts["space"] += 1
                seen.add(tuple(sorted(S)))
                counts["tests"] = 15 * len(seen)
                if len(basis(terms)) < 16:
                    counts["rejected"] += 1
                    break
            else:
                counts["survive"] += 1
    setup = counts["tests"] + counts["space"]
    n = get("meta")["setup"]
    assert n == counts["rejected"] + counts["survive"]
    return {
        "rows": measure(times, inputs, 4, False),
        "unique": len(seen),
        "batches": [[j, setup + j, j * n] for j in (1, 4, 8, 16, 32)],
        "counts": dict(counts),
        "crossing": setup // (counts["rejected"] - 1) + 1,
    }
