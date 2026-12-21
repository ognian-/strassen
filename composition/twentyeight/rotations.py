"""Potentials for periodic walks through changing corner trees."""

from functools import cache
from itertools import product

from ..twentyseven.rotations import run as legacy
from .common import XXVI, get


def pair_cost(profile, wire, spare):
    def demand(i, j, u, v):
        if u > v:
            return demand(j, i, v, u)
        if u:
            return 0
        if v == 2:
            return int(wire) if spare else 2
        q = min(t[1 + j + 4 * v] for t, n in profile if t[0] >> i & 1)
        if spare:
            return max(0, q - spare)
        return 2 * q - v

    return tuple(
        demand(i, j, a, b)
        for i, j, a, b in product(range(4), range(4), range(3), range(3))
    )


@cache
def solve(pair, spare, fee, goal):
    # The latest two links and three excesses. Each edge must satisfy
    # every suffix-interval lower bound. Keeping the last two demands
    # only can also yield a certificate.
    def req(i, j, a, b):
        return pair[((i * 4 + j) * 3 + a) * 3 + b]

    scale = 1 if spare else 2
    for length in (2, 3):
        states = []
        arcs = []
        ids = {}

        def add(t):
            if t not in ids:
                ids[t] = len(states)
                states.append(t)
            return ids[t]

        cap = max(pair)
        for i in range(4):
            add((i, (2,) * length, (cap,) * (length - 1)))
        for x, (i, p, q) in enumerate(states):
            out = []
            for b in range(2 if spare == 1 else 3):
                low = max(
                    0,
                    max(
                        req((i + h - length) % 4, i, a, b) - sum(q[h:])
                        for h, a in enumerate(p)
                    ),
                )
                for t in range(low, cap + 1):
                    y = add(((i + 1) % 4, p[1:] + (b,), q[1:] + (t,)))
                    out.append((y, 4 * (scale * b + t * fee) - goal * scale))
            arcs.append(out)
        d = [0] * len(states)
        for r in range(30):
            delta = 0
            for i, edges in enumerate(arcs):
                for j, w in edges:
                    if d[i] + w < d[j]:
                        d[j] = d[i] + w
                        delta += 1
            if not delta:
                return [length, len(states), sum(map(len, arcs)), r, min(d)]
    return None


def run(times, inputs):
    panel = get("rotations")
    data = get("rotations", XXVI)
    import json

    assert panel == json.loads(json.dumps(legacy({}, XXVI)))
    out = []
    for i, (v, z) in enumerate(zip(data, panel)):
        cert = []
        for wire in (0, 1):
            for spare in (0, 1, 2):
                pair = pair_cost(v["profiles"][wire]["profiles"], wire, spare)
                for fee in (1, 2):
                    key = f"{'wire' if wire else 'values'}/1/{spare}/{fee}"
                    g = v["costs"][key][0]
                    cert.append([key, g, solve(pair, spare, fee, g)])
        out.append(cert)
    return out
