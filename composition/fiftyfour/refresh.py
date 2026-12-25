"""Supplement an old Jones class before or after seeing the next edit."""

from collections import Counter
from functools import cache
from itertools import combinations
from math import isqrt

from ..fiftythree.horizons import audit
from ..liv_pilot.edits import base, changes
from ..liv_pilot.edits import run as pilot
from ._boxes import DELTA, NAMES, physical

RELEVANT = "adnuxy"
H = 9


def name(values):
    D = {}
    return [D.setdefault(v, len(D)) for v in values]


def width(n):
    return (n - 1).bit_length()


def payments(current, next_code):
    T = {}
    for i, j in zip(current, next_code, strict=True):
        T.setdefault(i, set()).add(j)
    return max(map(len, T.values()))


def steps(p, q):
    return [
        s + ("+" if x < y else "-")
        for s, x, y in zip(RELEVANT, p, q, strict=True)
        for _ in range(abs(x - y))
    ]


@cache
def prices(p):
    # Costs after a disclosed first move. Allow c=32 after c+.
    mask = [(i + 1, ["c-"] * (i + 1)) for i in range(33)]
    sign = [(i, ["c-"] * i) for i in range(33)]
    for v, b in changes(p, H):
        a, d, n, u, x, y = v
        V = ((a + u * u * (u * u - a)) ** 2 - 1) * (n + 4 * d * y) ** 2 + 1
        if V < 0:
            continue
        r = isqrt(V)
        q = (r - x) // u
        if q >= 0 and r * r == V and x + q * u == r:
            for i in range(max(0, q + b - H), min(33, q - b + H + 1)):
                if mask[i][0] > b + abs(q - i):
                    mask[i] = (
                        b + abs(q - i),
                        steps(p, v) + ["c+" if q > i else "c-"] * abs(q - i),
                    )
        for t in (q, q + 1):
            if t >= 1 and (x + u * (t - 1)) ** 2 <= V <= (x + u * t) ** 2:
                for i in range(max(1, t + b - H), min(33, t - b + H + 1)):
                    if sign[i][0] > b + abs(t - i):
                        sign[i] = (
                            b + abs(t - i),
                            steps(p, v) + ["c+" if t > i else "c-"] * abs(t - i),
                        )
    return mask, sign


def projection(edit):
    g = base(0)
    if edit:
        s, d = DELTA[edit]
        g[s] += d
        if s != "c" and g[s] < 0:
            return None
    return tuple(g[k] for k in RELEVANT), g["c"]


def classes(key, edit, h):
    z = projection(edit)
    if z is None:
        return [0] * 32
    p, d = z
    mask, sign = prices(p)
    if key == "mask":
        return name(j if j + d < 0 or mask[j + d][0] <= h else -1 for j in range(32))
    return name(
        -1 if j + d < 0 else sum(r <= h for r, _ in sign[1 : 1 + j + d])
        for j in range(32)
    )


def certificate(key, edit, i, j):
    p, d = projection(edit)
    if i + d < 0:
        return [edit]
    M, S = prices(p)
    if key == "mask":
        _, w = min(M[i + d], M[j + d])
    else:
        _, w = min(S[i + d + 1 : j + d + 1])
    return [edit] + w


def evaluate(key):
    rows = []
    for h in range(H):
        b = classes(key, None, h)
        c = classes(key, None, h + 1)
        after = [classes(key, e, h) for e in NAMES]
        joined = name(zip(b, *after, strict=True))
        assert joined == c == after[NAMES.index("u+")]
        m = payments(b, c)
        costs = [payments(b, v) for v in after]
        loans = []
        for edit, D, q in zip(NAMES, after, costs, strict=True):
            if q == 1:
                continue
            i, j = next(
                (x, y)
                for x, y in combinations(range(32), 2)
                if b[x] == b[y] and D[x] != D[y]
            )
            word = certificate(key, edit, i, j)
            assert len(word) == h + 1
            assert physical(base(i), word, key) != physical(base(j), word, key)
            loans.append([edit, i, j, word])
        faces = [int(i > 0) for i in range(32)]
        # A dense update table stores the destination color for each refined
        # source and physical edit. The color includes the immediate response.
        fresh = max(c) + 1
        bits = sum(width(max(q) + 1) for q in after) * fresh
        rows.append(
            {
                "h": h,
                "classes": b,
                "count": max(b) + 1,
                "with_faces": payments(faces, b),
                "pre": m,
                "post": max(costs),
                "conditional": sorted(Counter(costs).items()),
                "bits": [width(m), width(max(costs))],
                "update_cells": 50 * fresh,
                "update_bits": bits,
                "failures": loans,
            }
        )
    return rows


def run(times, inputs):
    hist, control = audit()
    baseline = pilot()
    result = {"control": control, "origins": {}, "all": {}}
    for key in ["mask", "sign"]:
        rows = evaluate(key)
        assert [r["count"] for r in rows] == baseline[
            "masks" if key == "mask" else "signs"
        ][:H]
        for j in (1, 2):
            assert [width(rows[j]["count"]), width(rows[j]["with_faces"])] == hist[
                "mask" if key == "mask" else "signs"
            ][j - 1][2:4]
        result["all"][key] = rows
    for op in [None, *NAMES]:
        z = projection(op)
        if z:
            p, d = z
            result["origins"][op or "start"] = [list(p), d]
    return result
