"""Controlled cyclic shifts, prefix-adjusted errors and three shears over F_7."""

import json
from collections import Counter
from functools import cache
from itertools import product

from .. import frontier_pilot as fp

N = 9


def columns(f):
    return tuple(tuple(f(i, j) % 7 for i in range(N)) for j in range(N))


def perm(f):
    return columns(lambda i, j: int(i == f(j)))


def plus(a, b, scale=1):
    return columns(lambda i, j: a[j][i] + scale * b[j][i])


def mul(a, b):
    return columns(lambda i, j: sum(a[k][i] * b[j][k] for k in range(N)))


def rank(a):
    rows = {}
    for x in a:
        v = list(x)
        for i in range(N):
            if not v[i]:
                continue
            if i not in rows:
                rows[i] = [t * pow(v[i], -1, 7) % 7 for t in v]
                break
            v = [(s - v[i] * t) % 7 for s, t in zip(v, rows[i])]
    return len(rows)


I = perm(lambda k: k)
O = columns(lambda i, j: 0)
SWAP = perm(lambda k: k // 3 + 3 * (k % 3))
FLIP = perm(lambda k: 3 * (-(k // 3) % 3) + k % 3)


def controlled(factor, offset):
    direct = perm(lambda k: 3 * (k // 3) + (k % 3 + factor * (k // 3) + offset) % 3)
    # Column j is the image of the jth basis element.
    F = columns(lambda i, j: 2 ** ((i % 3) * (j % 3)) if i // 3 == j // 3 else 0)
    inv = columns(lambda i, j: 5 * pow(2, -(i % 3) * (j % 3), 7) if i // 3 == j // 3 else 0)
    diag = columns(lambda i, j: pow(2, (i % 3) * (factor * (i // 3) + offset), 7) if i == j else 0)
    if mul(inv, mul(diag, F)) != direct:
        raise ArithmeticError("cyclic Fourier shift")
    return direct


@cache
def products(state, sign):
    # The correct contribution at *each* stage shifts by 2 sign x.
    # Over Z/3 their sum shifts by sign x.
    a, b, dead = state
    good = controlled(2 * sign, 0)
    wrong = controlled(2 * sign, 1)
    psi = mul(plus(good, wrong, b), plus(good, wrong, a)) if not dead else O
    scalar = (1 + a) * (1 + b) if not dead else 0
    phi = plus(O, I, scalar)
    phi_inverse = plus(O, I, pow(scalar or 1, -1, 7))
    normalized = mul(psi, phi_inverse)
    if mul(phi, phi_inverse) != (O if dead else I):
        raise ArithmeticError("completed inverse")
    correct = controlled(sign, 0)
    errors = [
        rank(plus(phi, O if dead else I, -1)),
        rank(plus(psi, O if dead else correct, -1)),
        rank(plus(normalized, correct, -1)),
    ]
    return normalized, errors


@cache
def exchanged(a, b, c):
    left = products(a, 1)[0]
    middle = mul(SWAP, mul(products(b, -1)[0], SWAP))
    right = products(c, 1)[0]
    observed = mul(FLIP, mul(right, mul(middle, left)))
    return rank(plus(observed, SWAP, -1))


def experiment(P, second, toggle, singular):
    # C1 maps i to i xor toggle. C2 drops one unused output on the singular control.
    size = 64
    drop = next((i for i in range(size) if i not in second and i ^ toggle not in P), 0)
    if not singular:
        drop = -1
    # Raw wrong maps are C1 P and C2 Q. Pull Q back by C1 before stacking.
    raw = set(second) - {drop}
    joint = P | {j ^ toggle for j in raw}
    types = Counter((int(j ^ toggle in P), int(j in second), int(j == drop)) for j in range(size))
    totals = [0] * 3
    for s, w in types.items():
        errors = products(s, 1)[1]
        for j, r in enumerate(errors):
            totals[j] += w * r
    if max(totals[:2]) > N * len(joint) or totals[2] > N * (len(joint) + int(singular)):
        raise ArithmeticError("prefix bound")
    reuse = sum(w * exchanged(s, s, s) for s, w in types.items())
    disjoint = sum(
        types[a] * types[b] * types[c] * exchanged(a, b, c) for a, b, c in product(types, repeat=3)
    )
    if reuse > 3 * totals[-1] or disjoint > 3 * size**2 * totals[-1]:
        raise ArithmeticError("three-shear error")
    return {
        "toggle": toggle,
        "drop": drop,
        "rank_sum": len(P) + len(raw),
        "raw": len(P | raw),
        "corrected": len(joint),
        "corank": int(singular),
        "error": totals,
        "types": [[*s, w] for s, w in sorted(types.items())],
        "exchange": [reuse, disjoint],
    }


def panel(t, m, n):
    P = {i for i in range(64) if t[m | i] != t[n | i]}
    shift = next(j for j in range(1, 64) if not P.intersection(i ^ j for i in P))
    Q = {i ^ shift for i in P}
    experiments = {}
    for kind, other in (("same", P), ("disjoint", Q)):
        for name, move in (("fixed", 0), ("moved", shift)):
            for mode in (False, True):
                label = f"{kind}_{name}" + ("_singular" if mode else "")
                experiments[label] = experiment(P, other, move, mode)
    return {"masks": [m, n], "support": sorted(P), "toggle": shift, "cases": experiments}


def run(times, inputs):
    # Regenerate E directly from the loop lists, independently of profile labels.
    raw = json.loads((inputs / "faces.json").read_text())["sample"]
    data = fp.acquisition(raw["loops"])(fp.u.BASES)[raw["level"] - 2]
    if data != raw["error"]:
        raise ArithmeticError("fresh digit table")
    first = next(
        (i, i | 1 << j) for i in range(64) for j in range(6) if data[i] != data[i | 1 << j]
    )
    graph = fp.extract(json.loads((fp.IX / "geometry.json").read_text())["full"])[1282529]
    pilot = [(1282529, *r, 1282529) for r in fp.routes(graph, {10, 16})]
    old = fp.acquisition(pilot)(fp.u.BASES)[0]
    return {
        "field": 7,
        "cyclic": 3,
        "auxiliary": 64,
        "stage_dimension": 576,
        "exchange_dimensions": [576, 9 * 64**3],
        "pilot": panel(old, 9, 17),
        "fresh": panel(data, *first),
    }
