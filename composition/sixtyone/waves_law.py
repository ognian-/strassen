"""Cyclic triality readings and marked seam transport on homometric words."""

import argparse
import json
from collections import Counter
from functools import cache
from itertools import pairwise, product
from pathlib import Path

from composition.lvi_pilot import transport as T
from composition.lvi_pilot import triples as O

from .waves_path import LONG

S = 2**34 * 841 * 80
EPS = S // 1024
WINDOWS = 82
BITS = list(product(range(2), repeat=5))
STATES = [v + ((-sum(v)) % 3,) for v in product(range(3), repeat=5)]


def motion(w):
    g = T.I
    for p, q in pairwise(T.path(w)):
        g = T.compose(T.edge(p, q), g)
    return g


def powers(g):
    out = [T.I]
    while (h := T.compose(g, out[-1])) != T.I:
        out.append(h)
        assert len(out) <= 16
    return out


def family(k):
    return ["A" * k + "BBA" + "B" * (k - 1), "A" * (k - 1) + "BAA" + "B" * k]


def seam(g):
    # T.experiment's fixed point at the seam in the common chart.
    out = []
    for quad in (False, True):
        b, d = (T.add(T.E[4], T.E[6]), T.E[3]) if quad else (T.E[2], T.E[7])
        v = T.act(g, T.add(T.scale(T.Q(1, 2), T.E[0]), b if quad else T.E[4]))
        out.append(tuple(map(str, T.seam(v, T.E[1], b, d, quad))))
    return out


def itinerary(k):
    a, b = map(motion, family(k))
    p, q = powers(a), powers(b)
    rows = []
    for i in range(8):
        g, h = p[i % len(p)], q[i % len(q)]
        x, y = seam(g), seam(h)
        rows.append(
            [
                g != h,
                "".join(
                    "1" if u != v else "0"
                    for U, V in zip(x, y, strict=True)
                    for u, v in zip(U, V, strict=True)
                ),
            ]
        )
    return {"k": k, "pair": [a, b], "orders": [len(p), len(q)], "rows": rows}


def alphas(bits, g=None, change=T.I):
    marks = [T.act(change, t) for t in O.frame(bits)]
    if g is None:
        v = [T.scale(29, t) for t in marks]
    else:
        v = [O.tilt(T.act(T.inverse(g), t)) for t in marks]
    phi = []
    for i in (0, 2):
        a, b, c = v[i : i + 3]
        f = T.dot(T.mul(a, b), c)
        assert f % 841 == 0
        phi.append(f // 841)
    return tuple(24 * 841 - t * t for t in phi), tuple(phi)


def up(x):
    return (x * x + S - 1) // S


def escape(pair):
    best = []
    for start in range(2):
        low = high = err = 0
        for t in range(WINDOWS - start):
            c = pair[(t + start) % 2] * (S // (841 * 80))
            err = ((2 * high + err) * err + S - 1) // S + EPS
            low, high = low * low // S + c, up(high) + c
            if low - err > 2 * S:
                best.append([t + 1, start, low - err])
                break
            if err >= 2 * S:
                break
    return min(best, default=None)


@cache
def trap(record):
    # An upper interval map over the entire cyclic itinerary.
    u = 0
    for _ in range(400):
        a = u
        for x, y in record:
            p = x * (S // (841 * 80)) + EPS
            q = y * (S // (841 * 80)) + EPS
            for _ in range(WINDOWS // 2 if len(record) > 1 else 1):
                u = up(up(u) + p) + q
                if u > 2 * S:
                    return None
        if u <= a:
            return [a, u]
    return None


@cache
def decide(pair):
    if ee := escape(pair):
        return "1", ee
    if dd := trap((pair,)):
        return "0", dd
    return "?", None


def bitkeys(h):
    x = tuple(int(j != 0) for j in h)
    w = x + x
    return [w[i : i + 5] for i in range(6)]


def oriented(g):
    pairs = {}
    phi = {}
    for b in BITS:
        pairs[b], phi[b] = alphas(b, g)
    if g is not None:
        # A gauge change of the complete pair must leave both signed forms alone.
        assert all(alphas(b, g) == alphas(b, T.compose(T.C, g), T.C) for b in BITS)
    w = sorted(set(pairs.values()))
    cert = [[p, *decide(p)] for p in w]
    codes = []
    joined = []
    junction = Counter()
    for h in STATES:
        labels = tuple(pairs[b] for b in bitkeys(h))
        code = "".join(decide(pair)[0] for pair in labels)
        codes.append(code)
        if "1" in code:
            joined.append("1")
        else:
            c = trap(labels)
            joined.append("0" if c else "?")
            if c:
                junction[tuple(c)] += 1
    return {
        "axes": g,
        "forms": list(phi.values()),
        "cert": cert,
        "counts": dict(Counter("".join(codes))),
        "simultaneous": dict(Counter(joined)),
        "codes": codes,
        "returns": "".join(joined),
        "jumps": [[list(k), v] for k, v in sorted(junction.items())],
    }


def summary(data):
    keys = ("forms", "codes", "returns")
    left = {}
    for k in keys:
        d = Counter()
        for row in data:
            idx = next(j for j, other in enumerate(data) if other[k] == row[k])
            d[idx] += 1
        left[k] = dict(d)
    return left


def run():
    U, V = map(motion, LONG)
    p = powers(U)
    assert p[5] == V and len(p) == 8
    for g in p:
        assert T.automorphism(g)
    traces = [oriented(g) for g in p]
    plain = oriented(None)
    return {
        "family": [itinerary(i) for i in (2, 3, 4, 5)],
        "scale": S,
        "classes": summary(traces),
        "power": traces,
        "plain": plain,
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, required=True)
    opt = cli.parse_args()
    opt.out.write_text(json.dumps(run(), sort_keys=True, separators=(",", ":")) + "\n")
