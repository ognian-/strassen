"""Two disclosed erasures in the full Jones population, over the integers."""

import argparse
import json
from functools import reduce
from itertools import combinations
from math import gcd
from pathlib import Path

import sympy as sp

from .joint import ADVANCED, FIRST, ROLES, STATES, N, dimensions, jones, section

PANELS = {
    "first": (FIRST, "o0236 3015 7401 0527 1436 1703"),
    "advanced": (ADVANCED, "o1235 3516 7415 6201 3712 6324"),
}


def checks(ws, extras):
    """A basis of the integral relation module, with the old trade first."""
    assert len(set(extras)) == len(extras) == 6
    assert all(x in ROLES or x[0] == "o" and x[1:] in STATES for x in extras)
    b = jones([w[1:] for w in ws])
    o = dimensions()
    a = b.col_join(o[[0, -1], :])
    for x in extras:
        a = a.col_join(o[STATES.index(x[1:]), :] if x[0] == "o" else jones([x]))
    linear, v, _, _ = section(b, o[0, :])
    l = sp.Matrix(linear)
    assert l * a[: N + 1, :] == sp.eye(N)
    rows = [
        [1 if w[0] == "+" else -1 for w in ws] + [-1, 1],
        [int(x) for x in v] + [0],
    ]
    for j in range(len(extras)):
        for row in rows:
            row.append(0)
        rows.append(list(a[N + 2 + j, :] * l) + [0] * (j + 1) + [-1])
    h = sp.Matrix(rows)
    assert h * a == sp.zeros(h.rows, N)
    return [[int(x) for x in row] for row in rows]


def puncture(rows, position):
    """Eliminate a unit at the removed address, retaining every other relation."""
    pivot, *tail = rows
    sign = pivot[position]
    assert abs(sign) == 1
    return [
        [
            x - y * sign * row[position]
            for j, (x, y) in enumerate(zip(row, pivot, strict=True))
            if j != position
        ]
        for row in tail
    ]


def index(u, v):
    g = 0
    for i, j in combinations(range(len(u)), 2):
        g = gcd(g, u[i] * v[j] - u[j] * v[i])
        if g == 1:
            break
    return g


def failure(rows):
    for (i, u), (j, v) in combinations(enumerate(zip(*rows, strict=True)), 2):
        d = index(u, v)
        if d != 1:
            return [i, j, d]
    return []


def cover(sets, size):
    """Minimum number of six-bit menus, all with the specified cardinality."""
    full = (1 << size) - 1
    if not sets or full != reduce(int.__or__, sets.values(), 0):
        return None
    for t in range(1, len(sets) + 1):
        for chosen in combinations(sets, t):
            hit = 0
            for menu in chosen:
                hit |= sets[menu]
            if hit == full:
                return list(chosen)
    raise AssertionError


def reserve(rows):
    # The first loss hits an old column i. The second may occur anywhere.
    # After removing i an old j must be primitive among the retained checks.
    differences = [[] for _ in range(72)]
    c = list(zip(*rows, strict=True))
    for i, j in combinations(range(72), 2):
        u, v = c[i], c[j]
        vals = [abs(x * u[0] - y * v[0]) for x, y in zip(u[1:], v[1:], strict=True)]
        assert gcd(*vals) == 1
        differences[i].append(vals)
        differences[j].append(vals)
    ok = {}
    for mask in range(64):
        slots = [0] + [k + 1 for k in range(6) if mask >> k & 1]
        ok[mask] = sum(
            1 << i
            for i, ds in enumerate(differences)
            if all(gcd(*(v[k] for k in slots)) == 1 for v in ds)
        )
    costs = [min(m.bit_count() for m, s in ok.items() if s >> i & 1) for i in range(72)]
    menus = [
        cover({m: s for m, s in ok.items() if m.bit_count() == k}, 72) for k in range(7)
    ]
    return {
        "by_address": costs,
        "minimum_menus": menus,
        "served_masks": list(ok.values()),
    }


def verify(words, extras):
    rows = checks(words, extras)
    assert not failure(rows)
    binary = []
    integer = []
    contrary = []
    for i in range(72):
        r = puncture(rows, i)
        signatures = [
            sum((x & 1) << j for j, x in enumerate(col)) for col in zip(*r, strict=True)
        ]
        if len(set(signatures) - {0}) != 77:
            continue
        binary.append(i)
        bad = failure(r)
        if bad:
            j, k, d = bad
            contrary.append([i, j + (j >= i), k + (k >= i), d])
        else:
            integer.append(i)
    return {
        "supplements": extras,
        "rows": rows,
        "signatures_allow": binary,
        "integer_allows": integer,
        "obstructions": contrary,
        "reserve": reserve(rows),
    }


def run():
    data = {name: verify(words, line.split()) for name, (words, line) in PANELS.items()}
    assert data["advanced"]["integer_allows"] == [58]
    return data


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, required=True)
    opt = cli.parse_args()
    opt.out.write_text(json.dumps(run(), sort_keys=True, indent=2) + "\n")
