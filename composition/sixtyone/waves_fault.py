"""Critical phases for a forbidden adjacency of two separately trapped windows."""

import argparse
import json
from itertools import chain
from math import isqrt
from pathlib import Path

from .waves_exact import BASE, LONG, escape, maplist

LO = (13784, 19784)
HI = (19608, 13784)
CENTRES = ((49268679, 1555471), (49268443, 1554544))
R = BASE // 1000


def step(seq, x=0, y=0, e=0):
    for a, b, _ in seq:
        e = ((2 * (isqrt(x * x + y * y) + 1) + e) * e + BASE - 1) // BASE + 2
        if e > BASE:
            return None
        x, y = (x * x - y * y) // BASE + a, 2 * x * y // BASE + b
        if x * x + y * y > 4 * BASE * BASE:
            return None
    return x, y, e


def distance(ball, centre):
    x, y, e = ball
    a, b = centre
    return isqrt((x - a) ** 2 + (y - b) ** 2) + 1 + e


def blocks(seq, c):
    starts = [(*step(seq[j:]), j) for j in range(len(seq))]
    out = []

    def visit(block):
        a, b = [(max(xs) + min(xs)) // 2 for xs in list(zip(*block, strict=True))[:2]]
        v = (a, b, max(distance(p[:3], (a, b)) for p in block))
        for t in range(50):
            if distance(v, c) < R:
                out.append((t, sorted(p[3] for p in block)))
                return
            v = step(seq, *v)
            if v is None:
                break
        assert len(block) > 1
        axis = max(
            range(2), key=lambda j: max(x[j] for x in block) - min(x[j] for x in block)
        )
        group = sorted(block, key=lambda x: x[axis])
        mid = len(group) // 2
        visit(group[:mid])
        visit(group[mid:])

    visit(starts)
    assert sorted(chain.from_iterable(v for _, v in out)) == list(range(len(seq)))
    return out


def probe(i, w):
    seq = 3 * maplist(LO, w) + maplist(HI, w)
    c = tuple(v * BASE // 10**8 for v in CENTRES[i])
    u = distance(step(seq, *c, R), c)
    assert u < R
    tests = blocks(seq, c)
    four = 4 * maplist(LO, w) + maplist(HI, w)
    t = escape(four, 44)
    assert t
    return {"word": w, "centre": c, "image": u, "entrances": tests, "four": t}


def run():
    return {
        "scale": BASE,
        "radius": R,
        "paths": [probe(i, w) for i, w in enumerate(LONG)],
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, required=True)
    opt = cli.parse_args()
    opt.out.write_text(json.dumps(run(), sort_keys=True, separators=(",", ":")) + "\n")
