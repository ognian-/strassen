"""Sage helper. Emit integer identities for verification without Sage."""

import json
import sys
from math import lcm
from pathlib import Path
from sage.all import QQ, PolynomialRing


def certificate(row, col):
    ring = PolynomialRing(QQ, names=["u%d" % i for i in range(31)])
    p = [ring.one(), *ring.gens()]
    eq = [
        sum((-1) ** (x & y).bit_count() * p[x] * p[16 + y] for x in r for y in c) - 1
        for r in row
        for c in col
    ]
    blocks = ring.one().lift(eq)
    assert sum(a * t for a, t in zip(blocks, eq)) == 1
    d = lcm(*(int(v.denominator()) for t in blocks for v in t.dict().values()))
    terms = sorted(
        [i, int(v * d), *[j + 1 for j, e in enumerate(m) for _ in range(e)]]
        for i, t in enumerate(blocks)
        for m, v in t.dict().items()
    )
    return [d, terms]


cases = json.loads(Path(sys.argv[1]).read_text())
Path(sys.argv[2]).write_text(json.dumps([certificate(*t) for t in cases]))
