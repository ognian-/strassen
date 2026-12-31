"""Undisclosed scale reuse, fresh baseline and repeated point control."""

import json

from .shortbands import LIMITS, recover

REQUIRES = ("shortbands", "doubleball")


def run(times, inputs):
    p = json.loads((inputs / "shortbands.json").read_text())["bands"]
    q = json.loads((inputs / "doubleball.json").read_text())
    out = []
    for (m, name, k, single, *_), data in zip(p, q, strict=True):
        assert [m, name, k] == [data[t] for t in ("dimension", "law", "k")]
        pair = data["paired"]
        fresh = data["independent"]
        same = None
        for parts in (2, 4, 16, 256):
            mixed = [v + (u - v) / parts for u, v in zip(pair, fresh)]
            repeated = [v + (u - v) / parts for u, v in zip(pair, single)]
            contrast = [q - r for q, r in zip(mixed, fresh)]
            vals = [recover(2**-k, m, u) for u in (mixed, repeated, contrast)]
            winner = [min(LIMITS, key=lambda n: abs(LIMITS[n] - v)) for v in vals]
            if same is None:
                same = vals[2]
            assert abs(vals[2] - same) < 1e-7
            out.append([m, name, k, parts, vals, winner])
    return out
