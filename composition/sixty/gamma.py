"""Exact block-law intersections, slot timing and critical rare collisions."""

import argparse
import json
from fractions import Fraction as Q
from itertools import product
from pathlib import Path

B = Q(11, 14)
H = B + Q(1, 14**3)
SLOPE = 1 - H
G = B * SLOPE
A = 6 * G - 1


def demand(r, u, s, alpha):
    z = max(0, SLOPE * r - s)
    a = min(G, z / u)
    return 6 * G - 5 * a + max(0, u * a - alpha)


def answer(u, s, alpha, flag=False):
    u, s, alpha = map(Q, (u, s, alpha))
    assert 0 < u <= 5 and 0 <= s <= SLOPE and alpha >= 0
    p = demand(1, u, s, alpha)
    if p >= 1:
        return Q(1), 5 / u - (0 if alpha > 0 or flag else 1) if p == 1 else Q(0)
    # Intersect the actual pieces, including saturation of the axial test.
    candidates = [G + max(0, u * G - alpha)]
    for v, h in [(5, 0), (5 - u, alpha)]:
        candidates.append(((6 * G - h) * u + v * s) / (u + v * SLOPE))
    roots = {r for r in candidates if G <= r < 1 and r == demand(r, u, s, alpha)}
    assert len(roots) == 1
    return roots.pop(), Q(0)


def graph(n, hits):
    # One writable slot per edge on the cyclic list of same-depth nodes.
    active = [
        j
        for j in range(n)
        if hits[j] and not hits[(j + 1) % n] and not hits[(j - 1) % n]
    ]
    slots = [None] * n
    for j in active:
        index = hits[j] - 1
        for slot, role, q in [((j - 1) % n, 1, index // 2), (j, 0, index % 2)]:
            assert slots[slot] is None
            slots[slot] = (role, q)
    decoded = []
    for j in range(n):
        x, y = slots[j - 1], slots[j]
        if x and y and x[0] == 1 and y[0] == 0:
            z = 2 * x[1] + y[1] + 1
            assert hits[j] == z
            decoded.append(j)
    assert decoded == active
    return len(active)


def bank(n):
    hist = [0] * (n + 1)
    for v in product(range(5), repeat=n):
        hist[n - v.count(0)] += graph(n, v)
    for k in range(1, n + 1):
        from math import comb

        assert hist[k] == n * comb(n - 3, k - 1) * 4**k
    return hist


def grid():
    powers = {}
    for u in (3, 5):
        widths = [Q(0), Q(1, 16), SLOPE - u * A / 5, SLOPE]
        for s in widths:
            for a in [Q(0), A / 2, A, A * 2, SLOPE]:
                exps = [answer(u, s, w, True) for w in [a, (1 + H) * a, 2 * a, SLOPE]]
                assert exps == sorted(exps, key=lambda p: (-p[0], p[1]))
                powers[f"{u}/{s}/{a}"] = [[str(r), str(b)] for r, b in exps]
    return powers


def run():
    assert A == Q(163, 19208)
    assert answer(3, 0, 0)[0] == Q(58113, 65842)
    assert answer(3, 0, 1)[0] == Q(58113, 78169)
    assert answer(5, 0, 1)[0] == Q(19371, 23317)
    assert answer(5, 0, A) == (1, 1)
    for u in (3, Q(20545, 4272), 5):
        width = SLOPE - u * A / 5
        assert answer(u, width, 1) == (1, 5 / Q(u))
    # With no bit the hidden threshold depends on the number of blocks.
    w = SLOPE - 3 * A / 2
    assert answer(3, w, 0) == (1, Q(2, 3))
    assert answer(3, w, 0, True) == (1, Q(5, 3))
    return {
        "banks": {str(n): bank(n) for n in range(3, 7)},
        "values": grid(),
        "examples": [
            [str(t) for t in answer(3, Q(1, 16), a)]
            for a in (Q(0), Q(1, 20), (1 + H) / 20, Q(1, 10), SLOPE)
        ],
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, required=True)
    opt = cli.parse_args()
    opt.out.write_text(json.dumps(run(), sort_keys=True, indent=2) + "\n")
