"""Helly obstructions in the actual optimal tied-action destinations."""

from collections import Counter
from itertools import combinations

from .common import prev


def run(times, inputs):
    result = []
    for row in prev("rdic")["tied"]:
        summary = Counter()
        witnesses = []
        for key, i, bits, _, blocks, _ in row["blocks"]:
            allowed = {}
            for r, g in enumerate(bits):
                for a in range(g.bit_length()):
                    if g >> a & 1:
                        mask = sum(
                            1 << j for j, t in enumerate(blocks) if t[r] >> a & 1
                        )
                        assert mask
                        allowed.setdefault(mask, (r, a))
            assert 2 <= len(blocks) <= 3
            # A minimal empty intersection needs a distinct private
            # destination for each omitted observation.
            for x, y in combinations(allowed, 2):
                summary["pairs"] += int(not x & y)
            if {3, 5, 6} <= allowed.keys():
                summary["triangles"] += 1
                witnesses.append([key, i, blocks, [allowed[j] for j in (3, 5, 6)]])
            summary[len(blocks), len(allowed)] += 1
        result.append(
            dict(
                width=row["width"],
                triangles=witnesses,
                counts=sorted((str(k), v) for k, v in summary.items()),
            )
        )
    return result
