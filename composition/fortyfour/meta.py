from fractions import Fraction as F

from ..fortythree import meta
from .common import get


def run(times, inputs):
    def bill(v):
        return sum(
            v[k]
            for k in ("validation_coordinates", "index_reads", "decisions")
            if k in v
        )

    examples = []
    for arm, rows in get("meta").items():
        if arm in ("samples", "skipped"):
            continue
        v = rows[1][4]
        examples.append(
            (
                arm,
                F(v["validation_coordinates"], v["memo_probes"]),
                bill(rows[1][0]),
                bill(rows[2][0]),
            )
        )
    cost, h = min(
        (sum(z if x >= h else y for _, x, y, z in examples), h)
        for h in [*(x for _, x, _, _ in examples), F(1000)]
    )
    fresh = meta.run(times, inputs, h)
    return dict(
        train=[[a, str(x), y, z] for a, x, y, z in examples],
        fit=[cost, str(h)],
        samples=fresh["samples"],
        held=[[bill(r[0]), r[5], r[0]] for r in fresh["held"]],
    )
